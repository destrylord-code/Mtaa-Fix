#!/usr/bin/env node
/**
 * Schema ↔ database coherence check.
 *
 * Prisma's own `validate`/`generate` require an engine binary download, which is
 * not always possible (offline CI, restricted sandbox). This script applies the
 * migration SQL to an ephemeral PGlite PostgreSQL instance and then verifies
 * that every model, column, enum and enum value declared in schema.prisma
 * actually exists in the migrated database, with a compatible type.
 *
 * It catches the class of mistake that matters most in review: code that uses a
 * field the database does not have (or a migration that forgot a column).
 *
 * Usage: npm run db:check
 */
import { PGlite } from '@electric-sql/pglite';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const backendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const schemaPath = path.join(backendDir, 'prisma', 'schema.prisma');
const migrationsDir = path.join(backendDir, 'prisma', 'migrations');

const schema = fs.readFileSync(schemaPath, 'utf8');

function parseEnums(source) {
  const enums = new Map();
  for (const match of source.matchAll(/^enum\s+(\w+)\s*\{([\s\S]*?)^\}/gm)) {
    const [, name, body] = match;
    const values = body
      .split('\n')
      .map((line) => line.trim())
      .filter((line) => line && !line.startsWith('//') && !line.startsWith('@@'))
      .map((line) => line.split(/\s+/)[0]);
    enums.set(name, values);
  }
  return enums;
}

function parseModels(source) {
  const models = new Map();
  for (const match of source.matchAll(/^model\s+(\w+)\s*\{([\s\S]*?)^\}/gm)) {
    const [, name, body] = match;
    const fields = [];
    let mappedName = name;
    for (const rawLine of body.split('\n')) {
      const line = rawLine.trim();
      if (!line || line.startsWith('//')) continue;
      if (line.startsWith('@@')) {
        const mapMatch = line.match(/@@map\("([^"]+)"\)/);
        if (mapMatch) mappedName = mapMatch[1];
        continue;
      }
      const fieldMatch = line.match(/^(\w+)\s+(\w+)(\[\])?(\?)?/);
      if (!fieldMatch) continue;
      const [, fieldName, fieldType, isList, isOptional] = fieldMatch;
      if (fieldType === 'Unsupported') continue;
      const attrMap = line.match(/@map\("([^"]+)"\)/);
      fields.push({
        name: fieldName,
        column: attrMap ? attrMap[1] : fieldName,
        type: fieldType,
        isList: Boolean(isList),
        optional: Boolean(isOptional),
        isId: /@id\b/.test(line),
        hasDefault: /@default\(/.test(line),
        updatedAt: /@updatedAt/.test(line),
      });
    }
    models.set(name, { name, table: mappedName, fields });
  }
  return models;
}

const enums = parseEnums(schema);
const models = parseModels(schema);
const modelNames = new Set(models.keys());

const expectedTypes = (field, enumNames) => {
  if (field.isList) return ['ARRAY'];
  if (enumNames.has(field.type)) return ['USER-DEFINED'];
  switch (field.type) {
    case 'String':
      return ['text', 'character varying', 'character'];
    case 'Int':
      return ['integer', 'bigint', 'smallint'];
    case 'Float':
      return ['double precision', 'real', 'numeric'];
    case 'Boolean':
      return ['boolean'];
    case 'DateTime':
      return ['timestamp without time zone', 'timestamp with time zone'];
    case 'Json':
      return ['jsonb', 'json'];
    case 'Decimal':
      return ['numeric', 'decimal'];
    case 'BigInt':
      return ['bigint'];
    case 'Bytes':
      return ['bytea'];
    default:
      return null;
  }
};

const db = await PGlite.create();
const applied = [];
for (const name of fs.readdirSync(migrationsDir).filter((n) => /^\d/.test(n)).sort()) {
  let sql = fs.readFileSync(path.join(migrationsDir, name, 'migration.sql'), 'utf8');
  // PGlite does not ship pgcrypto; mirror the substitution used by the test harness.
  if (name === '20261114160000_security_and_evidence_integrity') {
    sql = sql.replaceAll('gen_random_uuid()::text', "md5(random()::text || clock_timestamp()::text)");
    sql = sql.replaceAll('encode(sha256(convert_to("token", \'UTF8\')), \'hex\')', '"token"');
  }
  await db.exec(sql);
  applied.push(name);
}

const errors = [];
const warnings = [];

const tables = new Set(
  (await db.query(`SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'`))
    .rows.map((row) => row.table_name)
);

const columns = new Map();
for (const row of (
  await db.query(
    `SELECT table_name, column_name, data_type, udt_name, is_nullable, column_default
     FROM information_schema.columns WHERE table_schema = 'public'`
  )
).rows) {
  if (!columns.has(row.table_name)) columns.set(row.table_name, new Map());
  columns.get(row.table_name).set(row.column_name, row);
}

const dbEnums = new Map();
for (const row of (
  await db.query(
    `SELECT t.typname AS name, e.enumlabel AS value
     FROM pg_type t JOIN pg_enum e ON t.oid = e.enumtypid ORDER BY t.typname, e.enumsortorder`
  )
).rows) {
  if (!dbEnums.has(row.name)) dbEnums.set(row.name, []);
  dbEnums.get(row.name).push(row.value);
}

// 1. Enums
for (const [name, values] of enums.entries()) {
  const actual = dbEnums.get(name);
  if (!actual) {
    errors.push(`Enum ${name} is declared in schema.prisma but missing from the database.`);
    continue;
  }
  const missing = values.filter((value) => !actual.includes(value));
  const extra = actual.filter((value) => !values.includes(value));
  if (missing.length) errors.push(`Enum ${name} missing values in DB: ${missing.join(', ')}`);
  if (extra.length) warnings.push(`Enum ${name} has DB values not in schema: ${extra.join(', ')}`);
}

// 2. Models, tables and columns
let checkedFields = 0;
for (const model of models.values()) {
  if (!tables.has(model.table)) {
    errors.push(`Model ${model.name}: table "${model.table}" does not exist.`);
    continue;
  }
  const tableColumns = columns.get(model.table);
  for (const field of model.fields) {
    if (modelNames.has(field.type)) continue; // relation field
    checkedFields += 1;
    const column = tableColumns.get(field.column);
    if (!column) {
      errors.push(`Model ${model.name}: column "${model.table}"."${field.column}" is missing.`);
      continue;
    }
    const allowed = expectedTypes(field, new Set(enums.keys()));
    if (column.data_type === 'USER-DEFINED' && enums.has(field.type) && column.udt_name !== field.type) {
      errors.push(
        `Model ${model.name}.${field.name}: expected enum ${field.type} but DB column uses ${column.udt_name}.`
      );
      continue;
    }
    if (allowed && !allowed.includes(column.data_type)) {
      errors.push(
        `Model ${model.name}.${field.name}: expected ${allowed.join('/')} but DB column is ${column.data_type}.`
      );
    }
    if (!field.optional && !field.isList && column.is_nullable === 'YES' && !field.isId && !field.hasDefault && !field.updatedAt) {
      warnings.push(`Model ${model.name}.${field.name}: schema is required but DB column is nullable.`);
    }
  }
}

// ---------------------------------------------------------------------------
// 3. Data-operation smoke test
//    Exercises the exact constraints and query shapes the repositories rely on
//    (unique corroboration per resident, contribution aggregation, settings
//    upsert, report counter updates). Prisma's query builder is unavailable in
//    offline environments, so this proves the *database* contract instead.
// ---------------------------------------------------------------------------
const dataChecks = [];
const check = async (label, fn) => {
  try {
    await fn();
    dataChecks.push(`PASS ${label}`);
  } catch (error) {
    dataChecks.push(`FAIL ${label}: ${error.message}`);
    errors.push(`data operation failed — ${label}: ${error.message}`);
  }
};

const nowIso = new Date().toISOString();

await check('insert resident with pseudonym', async () => {
  await db.query(
    `INSERT INTO "users" ("id","name","email","password","role","pseudonym","updatedAt","createdAt")
     VALUES ('user-1','Alice','alice@example.test','hash','CITIZEN','Neighbour-AB12',$1,$1)`,
    [nowIso]
  );
  await db.query(
    `INSERT INTO "users" ("id","name","email","password","role","updatedAt","createdAt")
     VALUES ('user-2','Brian','brian@example.test','hash','CITIZEN',$1,$1)`,
    [nowIso]
  );
});

await check('pseudonym is unique', async () => {
  let rejected = false;
  try {
    await db.query(
      `INSERT INTO "users" ("id","name","email","password","role","pseudonym","updatedAt","createdAt")
       VALUES ('user-3','Cara','cara@example.test','hash','CITIZEN','Neighbour-AB12',$1,$1)`,
      [nowIso]
    );
  } catch {
    rejected = true;
  }
  if (!rejected) throw new Error('duplicate pseudonym was accepted');
});

await check('create category, subcategory with severity and SLA', async () => {
  await db.query(
    `INSERT INTO "categories" ("id","name","code","isActive","createdAt","updatedAt")
     VALUES ('cat-1','Drainage','DRAINAGE',true,$1,$1)`,
    [nowIso]
  );
  await db.query(
    `INSERT INTO "subcategories" ("id","categoryId","name","code","severity","slaHours","defaultPriority","isActive","createdAt","updatedAt")
     VALUES ('sub-1','cat-1','Active flooding','ACTIVE_FLOODING',5,24,'HIGH',true,$1,$1)`,
    [nowIso]
  );
});

await check('create report with scoring and tracking columns', async () => {
  await db.query(
    `INSERT INTO "reports"
       ("id","title","description","category","subCategory","subcategoryId","status","priority",
        "affectedScope","trackingKeyHash","priorityScore","priorityFactors","priorityComputedAt",
        "createdAt","updatedAt")
     VALUES ('rep-1','Flooding','Water entered homes','Drainage','Active flooding','sub-1','SUBMITTED','HIGH',
             'VILLAGE','abc123',72.5,$1,$2,$2,$2)`,
    [JSON.stringify([{ code: 'SEVERITY', points: 60 }]), nowIso]
  );
});

await check('one corroboration per resident per report', async () => {
  await db.query(
    `INSERT INTO "report_verifications" ("id","reportId","userId","outcome","createdAt")
     VALUES ('ver-1','rep-1','user-2','CONFIRMED',$1)`,
    [nowIso]
  );
  let rejected = false;
  try {
    await db.query(
      `INSERT INTO "report_verifications" ("id","reportId","userId","outcome","createdAt")
       VALUES ('ver-2','rep-1','user-2','DISPUTED',$1)`,
      [nowIso]
    );
  } catch {
    rejected = true;
  }
  if (!rejected) throw new Error('duplicate corroboration was accepted');
});

await check('corroboration counters and outcome grouping', async () => {
  await db.query(
    `UPDATE "reports" SET "corroborationCount" = 1, "disputeCount" = 0 WHERE "id" = 'rep-1'`
  );
  const grouped = await db.query(
    `SELECT "outcome", COUNT(*)::int AS total FROM "report_verifications"
     WHERE "reportId" = $1 GROUP BY "outcome"`,
    ['rep-1']
  );
  if (grouped.rows.length !== 1 || grouped.rows[0].total !== 1) {
    throw new Error(`unexpected grouping ${JSON.stringify(grouped.rows)}`);
  }
});

await check('contribution ledger aggregation by resident', async () => {
  await db.query(
    `INSERT INTO "contribution_events" ("id","userId","reportId","type","points","weight","verified","createdAt")
     VALUES ('ev-1','user-2','rep-1','CORROBORATION_UPHELD',3,1,true,$1),
            ('ev-2','user-2',NULL,'REPORT_SUBMITTED',10,1,true,$1)`,
    [nowIso]
  );
  const totals = await db.query(
    `SELECT "userId", SUM("points")::int AS points, COUNT(*)::int AS events
     FROM "contribution_events" WHERE "verified" = true GROUP BY "userId" ORDER BY points DESC`
  );
  if (totals.rows[0]?.points !== 13) throw new Error(`unexpected totals ${JSON.stringify(totals.rows)}`);
});

await check('settings upsert (insert then update)', async () => {
  await db.query(
    `INSERT INTO "system_settings" ("key","value","updatedById","updatedAt")
     VALUES ('community.verificationThreshold','3','user-1',$1)
     ON CONFLICT ("key") DO UPDATE SET "value" = EXCLUDED."value", "updatedAt" = EXCLUDED."updatedAt"`,
    [nowIso]
  );
  await db.query(
    `INSERT INTO "system_settings" ("key","value","updatedById","updatedAt")
     VALUES ('community.verificationThreshold','2','user-1',$1)
     ON CONFLICT ("key") DO UPDATE SET "value" = EXCLUDED."value", "updatedAt" = EXCLUDED."updatedAt"`,
    [nowIso]
  );
  const row = await db.query(
    `SELECT "value" FROM "system_settings" WHERE "key" = 'community.verificationThreshold'`
  );
  if (row.rows[0]?.value !== '2') throw new Error('upsert did not update the value');
});

await check('deleting a user cascades corroborations and ledger rows', async () => {
  await db.query(`DELETE FROM "users" WHERE "id" = 'user-2'`);
  const verifications = await db.query(`SELECT COUNT(*)::int AS n FROM "report_verifications"`);
  const events = await db.query(`SELECT COUNT(*)::int AS n FROM "contribution_events"`);
  if (verifications.rows[0].n !== 0 || events.rows[0].n !== 0) {
    throw new Error('dependent rows survived the delete');
  }
});

console.log(`[schema-check] applied ${applied.length} migrations`);
console.log(`[schema-check] ${models.size} models, ${enums.size} enums, ${checkedFields} scalar fields checked`);

if (warnings.length) {
  console.log(`\n${warnings.length} warning(s):`);
  for (const warning of warnings) console.log(`  • ${warning}`);
}

if (errors.length) {
  console.error(`\n${errors.length} error(s):`);
  for (const error of errors) console.error(`  ✗ ${error}`);
  await db.close();
  process.exit(1);
}

for (const line of dataChecks) console.log(`  ${line}`);

console.log('\nSchema and migrated database are consistent.');
await db.close();
