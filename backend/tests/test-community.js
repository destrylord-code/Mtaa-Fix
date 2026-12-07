import './setup.js';
import http from 'http';

process.env.NODE_ENV = 'test';
process.env.PORT = '5067';

import bcrypt from 'bcryptjs';
import app from '../index.js';
import db from '../config/db.js';
import { generateAccessToken } from '../utils/jwt.js';

let server;
let passed = 0;
let failed = 0;

function request(method, path, body = null, headers = {}) {
  return new Promise((resolve, reject) => {
    const postData = body ? JSON.stringify(body) : null;
    const reqHeaders = {
      ...headers,
      ...(postData && {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(postData),
      }),
    };

    const req = http.request(
      { hostname: '127.0.0.1', port: 5067, path, method, headers: reqHeaders },
      (res) => {
        let data = '';
        res.on('data', (chunk) => {
          data += chunk;
        });
        res.on('end', () => {
          try {
            resolve({ status: res.statusCode, headers: res.headers, body: JSON.parse(data) });
          } catch (e) {
            resolve({ status: res.statusCode, headers: res.headers, raw: data });
          }
        });
      }
    );

    req.on('error', reject);
    if (postData) req.write(postData);
    req.end();
  });
}

function check(label, condition, details = '') {
  if (condition) {
    passed += 1;
    console.log(`✓ ${label}`);
  } else {
    failed += 1;
    console.error(`✗ ${label}${details ? ` — ${details}` : ''}`);
  }
}

const bearer = (token) => ({ Authorization: `Bearer ${token}` });

async function runCommunityTests() {
  console.log('--- STARTING COMMUNITY VERIFICATION, POINTS, TRACKING & SETTINGS TESTS ---');
  server = app.listen(5067);
  await new Promise((r) => setTimeout(r, 100));

  try {
    const id = Date.now();
    const category = await db.createCategory({
      name: `Flooding ${id}`,
      code: `FLOOD_${id}`,
      isActive: true,
    });
    await db.createSubcategory({
      categoryId: category.id,
      name: 'Active flooding',
      severity: 5,
      slaHours: 2,
      defaultPriority: 'HIGH',
    });
    const department = await db.createDepartment({ name: `Works ${id}`, code: `WORKS_${id}` });

    const makeUser = async (name, role, extra = {}) => {
      const user = await db.createUser({
        name,
        email: `${name.toLowerCase().replace(/[^a-z]/g, '')}.${id}@example.com`,
        password: bcrypt.hashSync('correct-password', 4),
        role,
        isVerified: true,
        emailVerified: true,
        ward: 'Westlands Central',
        ...extra,
      });
      return { user, token: generateAccessToken({ id: user.id, email: user.email, role: user.role }) };
    };

    const alice = await makeUser('Alice Reporter', 'CITIZEN');
    const brian = await makeUser('Brian Neighbour', 'CITIZEN');
    const admin = await makeUser('Dana Admin', 'SUPER_ADMIN');
    await makeUser('Olive Officer', 'OFFICER', { departmentId: department.id });

    // ---------------------------------------------------------------- report
    const createRes = await request(
      'POST',
      '/api/reports',
      {
        title: 'Flood water entering homes',
        description: 'Storm water has been flowing into three houses on the lane since last night.',
        category: category.name,
        subCategory: 'Active flooding',
        affectedScope: 'VILLAGE',
        latitude: -0.681234,
        longitude: 34.771234,
        county: 'Nairobi City',
        subCounty: 'Westlands',
        ward: 'Westlands Central',
      },
      bearer(alice.token)
    );
    const report = createRes.body?.data?.report;
    check('1. report submitted', createRes.status === 201, `status ${createRes.status}`);
    check(
      '2. priority derived server-side (severity 5 floor)',
      ['HIGH', 'URGENT', 'CRITICAL'].includes(report?.priority),
      `priority ${report?.priority}`
    );
    check(
      '3. priority factors explain the score',
      Array.isArray(report?.priorityFactors) && report.priorityFactors.some((f) => f.code === 'SEVERITY'),
      JSON.stringify(report?.priorityFactors)
    );
    check('4. affected scope persisted', report?.affectedScope === 'VILLAGE', report?.affectedScope);

    // ------------------------------------------------------- corroboration
    const selfCorroboration = await request(
      'POST',
      `/api/reports/${report.id}/corroborations`,
      { outcome: 'CONFIRMED' },
      bearer(alice.token)
    );
    check('5. reporter cannot corroborate own report', selfCorroboration.status === 409);

    const staffCorroboration = await request(
      'POST',
      `/api/reports/${report.id}/corroborations`,
      { outcome: 'CONFIRMED' },
      bearer(admin.token)
    );
    check('6. staff cannot corroborate as residents', staffCorroboration.status === 403);

    const corroborate = await request(
      'POST',
      `/api/reports/${report.id}/corroborations`,
      { outcome: 'CONFIRMED', note: 'I saw the water too.' },
      bearer(brian.token)
    );
    check('7. resident corroboration created', corroborate.status === 201, `status ${corroborate.status}`);
    check(
      '8. corroboration counted and points awarded',
      corroborate.body?.data?.summary?.confirmed === 1 && corroborate.body?.data?.pointsAwarded === 3,
      JSON.stringify(corroborate.body?.data)
    );

    const changeMind = await request(
      'POST',
      `/api/reports/${report.id}/corroborations`,
      { outcome: 'DISPUTED' },
      bearer(brian.token)
    );
    check(
      '9. a resident has one live verification per report',
      changeMind.status === 200 &&
        changeMind.body?.data?.summary?.confirmed === 0 &&
        changeMind.body?.data?.summary?.disputed === 1,
      JSON.stringify(changeMind.body?.data?.summary)
    );

    const publicList = await request('GET', `/api/reports/${report.id}/corroborations`);
    const listed = publicList.body?.data?.corroborations?.[0];
    check(
      '10. public corroboration list is pseudonymous',
      publicList.status === 200 && listed && !listed.name && Boolean(listed.resident),
      JSON.stringify(listed)
    );

    const viewerList = await request(
      'GET',
      `/api/reports/${report.id}/corroborations`,
      null,
      bearer(brian.token)
    );
    check(
      '10b. authenticated viewer sees their own corroboration',
      viewerList.body?.data?.mine?.outcome === 'DISPUTED' && viewerList.body?.data?.isReporter === false,
      JSON.stringify(viewerList.body?.data?.mine)
    );

    const withdraw = await request(
      'DELETE',
      `/api/reports/${report.id}/corroborations`,
      null,
      bearer(brian.token)
    );
    check('11. resident can withdraw corroboration', withdraw.status === 200);

    // --------------------------------------------------------------- map
    const mapRes = await request('GET', `/api/map/reports?category=${encodeURIComponent(category.name)}`);
    const mapItem = mapRes.body?.data?.reports?.[0];
    check(
      '12. public map exposes coarse coordinates only',
      mapRes.status === 200 && mapItem && Math.abs(mapItem.latitude) === 0.681,
      JSON.stringify(mapItem)
    );
    check(
      '13. public map hides reporter identity',
      mapItem && !('reporterId' in mapItem) && !('referenceCode' in mapItem),
      JSON.stringify(mapItem)
    );

    // ---------------------------------------------------------- tracking
    const guestRes = await request('POST', '/api/reports/guest', {
      title: 'Burst pipe on the road',
      description: 'Water is running across the road and eroding the shoulder near the shops.',
      category: category.name,
      subCategory: 'Active flooding',
      county: 'Nairobi City',
      subCounty: 'Westlands',
      ward: 'Westlands Central',
    });
    const tracking = guestRes.body?.data?.tracking;
    check('14. guest report issued a tracking key', guestRes.status === 201 && Boolean(tracking?.trackingKey));

    const trackOk = await request('POST', '/api/reports/track', {
      referenceCode: tracking.referenceCode,
      trackingKey: tracking.trackingKey,
    });
    check(
      '15. anonymous tracking works with reference + key',
      trackOk.status === 200 && trackOk.body?.data?.report?.referenceCode === tracking.referenceCode,
      JSON.stringify(trackOk.body)
    );
    check(
      '16. tracking view hides reporter fields',
      trackOk.body?.data?.report && !('reporterId' in trackOk.body.data.report)
    );

    const trackWrong = await request('POST', '/api/reports/track', {
      referenceCode: tracking.referenceCode,
      trackingKey: 'x'.repeat(43),
    });
    check('17. wrong tracking key is rejected', trackWrong.status === 404);

    const trackMalformed = await request('POST', '/api/reports/track', {
      referenceCode: 'nope',
      trackingKey: 'x'.repeat(43),
    });
    check('18. malformed reference code rejected', trackMalformed.status === 400);

    // Anonymous reporter can close the loop after a resolution is proposed.
    const guestReport = guestRes.body?.data?.report;
    await db.updateReport(guestReport.id, {
      status: 'RESOLVED',
      resolutionStatus: 'PENDING',
      resolvedAt: new Date(),
      resolutionNotes: 'Drain cleared and shoulder reinstated.',
    });
    const guestAccept = await request('POST', '/api/reports/track/resolution', {
      referenceCode: tracking.referenceCode,
      trackingKey: tracking.trackingKey,
      decision: 'ACCEPT',
      rating: 4,
    });
    check(
      '18b. anonymous reporter can accept a resolution with the tracking key',
      guestAccept.status === 200 && guestAccept.body?.data?.report?.status === 'CLOSED',
      JSON.stringify(guestAccept.body)
    );

    // ---------------------------------------------------------- reputation
    const reputation = await request('GET', '/api/contributions/me', null, bearer(brian.token));
    const rep = reputation.body?.data?.reputation;
    check(
      '19. reputation exposes pseudonym, points and level',
      reputation.status === 200 && rep?.pseudonym && rep.points >= 3 && rep.level?.label,
      JSON.stringify(rep && { pseudonym: rep.pseudonym, points: rep.points, level: rep.level?.label })
    );
    check(
      '20. badges are computed from the ledger',
      Array.isArray(rep?.badges) && rep.badges.some((b) => b.key === 'COMMUNITY_EYE')
    );

    const leaderboard = await request('GET', '/api/contributions/leaderboard?limit=5');
    check(
      '21. leaderboard is public and pseudonymous',
      leaderboard.status === 200 &&
        Array.isArray(leaderboard.body?.data?.entries) &&
        leaderboard.body.data.entries.every((e) => e.pseudonym && !e.email)
    );

    // ------------------------------------------------------------ settings
    const defaults = await request('GET', '/api/settings', null, bearer(admin.token));
    check(
      '22. settings endpoint returns typed defaults',
      defaults.status === 200 && defaults.body?.data?.settings?.['community.verificationThreshold'] === 3,
      JSON.stringify(defaults.body?.data?.settings)
    );

    const update = await request(
      'PUT',
      '/api/settings',
      { 'community.verificationThreshold': 2, 'sla.defaultHours': 24 },
      bearer(admin.token)
    );
    check('23. admin can persist settings', update.status === 200, JSON.stringify(update.body));

    const persisted = await request('GET', '/api/settings', null, bearer(admin.token));
    check(
      '24. settings survive a re-read',
      persisted.body?.data?.settings?.['community.verificationThreshold'] === 2 &&
        persisted.body.data.settings['sla.defaultHours'] === 24
    );

    const badSetting = await request('PUT', '/api/settings', { 'nope.setting': 1 }, bearer(admin.token));
    check('25. unknown settings are rejected', badSetting.status === 400);

    const citizenSetting = await request('PUT', '/api/settings', { 'sla.defaultHours': 12 }, bearer(alice.token));
    check('26. residents cannot change settings', citizenSetting.status === 403);

    // ------------------------------------------------- resolution & points
    await db.updateReport(report.id, { status: 'RESOLVED', resolutionStatus: 'PENDING', resolvedAt: new Date() });
    const accept = await request(
      'POST',
      `/api/reports/${report.id}/accept-resolution`,
      { feedback: 'Fixed quickly, thank you.', rating: 5 },
      bearer(alice.token)
    );
    check('27. reporter accepts the resolution', accept.status === 200 && accept.body?.data?.report?.status === 'CLOSED', JSON.stringify(accept.body));
    const aliceRep = await request('GET', '/api/contributions/me', null, bearer(alice.token));
    check(
      '28. resolution confirmation is rewarded',
      aliceRep.body?.data?.reputation?.counts?.resolutionsConfirmed === 1,
      JSON.stringify(aliceRep.body?.data?.reputation?.counts)
    );

    // --------------------------------------------------- priority override
    const override = await request(
      'PATCH',
      `/api/reports/${report.id}/priority`,
      { priority: 'LOW', reason: 'Duplicate of an earlier works order, kept for records.' },
      bearer(admin.token)
    );
    check(
      '29. priority override stored with reason',
      override.status === 200 && override.body?.data?.priority?.overridden === true
    );

    const recalc = await request('POST', '/api/reports/recalculate-priorities', {}, bearer(admin.token));
    const afterRecalc = await request('GET', `/api/reports/${report.id}`, null, bearer(admin.token));
    check(
      '30. recalculation never overwrites a manual override',
      recalc.status === 200 && afterRecalc.body?.data?.report?.priority === 'LOW',
      JSON.stringify(afterRecalc.body?.data?.report?.priority)
    );

    // --------------------------------------------------------------- SLA
    const sla = await request('GET', '/api/dashboard/sla', null, bearer(admin.token));
    check(
      '31. SLA metrics endpoint returns compliance data',
      sla.status === 200 && 'complianceRate' in (sla.body?.data || {}) && Array.isArray(sla.body?.data?.byCategory),
      JSON.stringify(sla.body?.data)
    );

    // -------------------------------------------------------- auth events
    await request('POST', '/api/auth/login', { email: brian.user.email, password: 'wrong-password' });
    const login = await request('POST', '/api/auth/login', { email: brian.user.email, password: 'correct-password' });
    check('32. login still works', login.status === 200, JSON.stringify(login.body));

    const events = await request('GET', '/api/audit-logs/auth-events?limit=20', null, bearer(admin.token));
    const actions = (events.body?.data?.events || []).map((e) => e.action);
    check(
      '33. auth events audited (success and failure)',
      events.status === 200 && actions.includes('AUTH_LOGIN_FAILED') && actions.includes('AUTH_LOGIN_SUCCEEDED'),
      actions.join(',')
    );
  } catch (error) {
    failed += 1;
    console.error('✗ UNEXPECTED ERROR', error);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }

  console.log(`\nCommunity tests: ${passed} passed, ${failed} failed.`);
  if (failed > 0) process.exit(1);
}

runCommunityTests();
