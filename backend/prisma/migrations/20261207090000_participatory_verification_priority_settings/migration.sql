-- Participatory verification, explainable priority, civic contribution and
-- persisted platform settings.

-- The ReportPriority enum has carried CRITICAL in schema.prisma since the
-- research-requirement expansion, but the initial migration only created
-- LOW/MEDIUM/HIGH/URGENT. Add the missing label so priority bands and manual
-- overrides can be persisted.
ALTER TYPE "ReportPriority" ADD VALUE IF NOT EXISTS 'CRITICAL';

-- CreateEnum
CREATE TYPE "AffectedScope" AS ENUM ('SINGLE_PERSON', 'HOUSEHOLD', 'STREET', 'VILLAGE', 'WARD_WIDE');

-- CreateEnum
CREATE TYPE "CorroborationOutcome" AS ENUM ('CONFIRMED', 'DISPUTED', 'ADDITIONAL_INFO');

-- CreateEnum
CREATE TYPE "ContributionType" AS ENUM ('REPORT_SUBMITTED', 'REPORT_VERIFIED', 'CORROBORATION_UPHELD', 'CORROBORATION_REJECTED', 'RESOLUTION_CONFIRMED', 'REPORT_RESOLVED');

-- AlterTable: taxonomy severity drives the priority score
ALTER TABLE "subcategories" ADD COLUMN "severity" INTEGER NOT NULL DEFAULT 3;

-- AlterTable: durable pseudonym and erasure marker
ALTER TABLE "users" ADD COLUMN "pseudonym" TEXT,
ADD COLUMN "erasedAt" TIMESTAMP(3);

-- AlterTable: report scoring, anonymous tracking and corroboration counters
ALTER TABLE "reports"
ADD COLUMN "affectedScope" "AffectedScope" NOT NULL DEFAULT 'STREET',
ADD COLUMN "trackingKeyHash" TEXT,
ADD COLUMN "corroborationCount" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN "disputeCount" INTEGER NOT NULL DEFAULT 0,
ADD COLUMN "priorityScore" DOUBLE PRECISION,
ADD COLUMN "priorityFactors" JSONB,
ADD COLUMN "priorityComputedAt" TIMESTAMP(3),
ADD COLUMN "priorityOverride" BOOLEAN NOT NULL DEFAULT false,
ADD COLUMN "priorityOverrideReason" TEXT,
ADD COLUMN "priorityOverriddenById" TEXT,
ADD COLUMN "priorityOverriddenAt" TIMESTAMP(3);

-- CreateIndex
CREATE UNIQUE INDEX "users_pseudonym_key" ON "users"("pseudonym");

-- CreateTable
CREATE TABLE "report_verifications" (
    "id" TEXT NOT NULL,
    "reportId" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "outcome" "CorroborationOutcome" NOT NULL,
    "note" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "report_verifications_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "contribution_events" (
    "id" TEXT NOT NULL,
    "userId" TEXT NOT NULL,
    "reportId" TEXT,
    "type" "ContributionType" NOT NULL,
    "points" INTEGER NOT NULL DEFAULT 0,
    "weight" DOUBLE PRECISION NOT NULL DEFAULT 1,
    "verified" BOOLEAN NOT NULL DEFAULT true,
    "note" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "contribution_events_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "system_settings" (
    "key" TEXT NOT NULL,
    "value" TEXT NOT NULL,
    "updatedById" TEXT,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "system_settings_pkey" PRIMARY KEY ("key")
);

-- CreateIndex
CREATE UNIQUE INDEX "report_verifications_reportId_userId_key" ON "report_verifications"("reportId", "userId");
CREATE INDEX "report_verifications_reportId_idx" ON "report_verifications"("reportId");
CREATE INDEX "report_verifications_userId_idx" ON "report_verifications"("userId");

-- CreateIndex
CREATE INDEX "contribution_events_userId_createdAt_idx" ON "contribution_events"("userId", "createdAt");
CREATE INDEX "contribution_events_reportId_idx" ON "contribution_events"("reportId");

-- AddForeignKey
ALTER TABLE "report_verifications" ADD CONSTRAINT "report_verifications_reportId_fkey" FOREIGN KEY ("reportId") REFERENCES "reports"("id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "report_verifications" ADD CONSTRAINT "report_verifications_userId_fkey" FOREIGN KEY ("userId") REFERENCES "users"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "contribution_events" ADD CONSTRAINT "contribution_events_userId_fkey" FOREIGN KEY ("userId") REFERENCES "users"("id") ON DELETE CASCADE ON UPDATE CASCADE;
ALTER TABLE "contribution_events" ADD CONSTRAINT "contribution_events_reportId_fkey" FOREIGN KEY ("reportId") REFERENCES "reports"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "system_settings" ADD CONSTRAINT "system_settings_updatedById_fkey" FOREIGN KEY ("updatedById") REFERENCES "users"("id") ON DELETE SET NULL ON UPDATE CASCADE;
