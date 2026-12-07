import { getPrismaClient, checkIsPrisma } from '../repositories/client.js';
import { memoryStore } from '../repositories/memoryStore.js';
import { attachmentRepository } from '../repositories/attachmentRepository.js';
import { userRepository } from '../repositories/userRepository.js';
import { tokenRepository } from '../repositories/tokenRepository.js';
import { reportRepository } from '../repositories/reportRepository.js';
import { categoryRepository } from '../repositories/categoryRepository.js';
import { subcategoryRepository } from '../repositories/subcategoryRepository.js';
import locationRepository from '../repositories/locationRepository.js';
import departmentRepository from '../repositories/departmentRepository.js';
import officerRepository from '../repositories/officerRepository.js';
import assignmentRepository from '../repositories/assignmentRepository.js';
import officialRepository from '../repositories/officialRepository.js';
import routingRuleRepository from '../repositories/routingRuleRepository.js';
import fieldInspectionRepository from '../repositories/fieldInspectionRepository.js';
import workUpdateRepository from '../repositories/workUpdateRepository.js';
import resolutionRepository from '../repositories/resolutionRepository.js';
import reportFollowUpRepository from '../repositories/reportFollowUpRepository.js';
import citizenVerificationRepository from '../repositories/citizenVerificationRepository.js';
import notificationRepository from '../repositories/notificationRepository.js';
import escalationRepository from '../repositories/escalationRepository.js';
import auditLogRepository from '../repositories/auditLogRepository.js';
import verificationRepository from '../repositories/verificationRepository.js';
import contributionRepository from '../repositories/contributionRepository.js';
import settingsRepository from '../repositories/settingsRepository.js';

export const db = {
  ...attachmentRepository,
  get isPrisma() {
    return checkIsPrisma();
  },

  get rawPrisma() {
    return getPrismaClient();
  },

  memoryStore,

  ...userRepository,
  ...tokenRepository,
  ...reportRepository,
  ...categoryRepository,
  ...subcategoryRepository,
  ...locationRepository,
  ...departmentRepository,
  ...officerRepository,
  ...assignmentRepository,
  ...officialRepository,
  ...routingRuleRepository,
  ...notificationRepository,
  ...escalationRepository,
  ...auditLogRepository,
  ...fieldInspectionRepository,
  ...workUpdateRepository,
  ...resolutionRepository,
  ...reportFollowUpRepository,
  ...citizenVerificationRepository,
  ...verificationRepository,
  ...contributionRepository,
  ...settingsRepository,
};

export default db;
