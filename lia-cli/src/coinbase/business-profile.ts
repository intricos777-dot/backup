// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { loadConfig } from "../config.js";

export interface CoinbaseBusinessProfile {
  legalName: string;
  dbaName: string;
  entityType: string;
  industry: string;
  businessEmail: string;
  phone: string;
  country: string;
  state: string;
  city: string;
  address: string;
  useCase: string;
  expectedVolume: string;
  sourceOfFunds: string;
  website: string;
  taxId: string;
}

export function getBusinessProfile(): CoinbaseBusinessProfile {
  const config = loadConfig();
  const coinbase = config.coinbase || {};
  return {
    legalName: "Polsia Emergency Response LLC",
    dbaName: "Polsia",
    entityType: "LLC",
    industry: "Emergency Response Services / Remote Dispatch Platform",
    businessEmail: coinbase.destinationEmail || process.env.COINBASE_BUSINESS_EMAIL || "intricos73@gmail.com",
    phone: process.env.COINBASE_BUSINESS_PHONE || "",
    country: "US",
    state: process.env.COINBASE_BUSINESS_STATE || "WA",
    city: process.env.COINBASE_BUSINESS_CITY || "Sedro Woolley",
    address: process.env.COINBASE_BUSINESS_ADDRESS || "",
    useCase: "Accept and sweep operational crypto payments for remote emergency responder dispatch, incident payments, and local patrol reimbursements.",
    expectedVolume: process.env.COINBASE_BUSINESS_VOLUME || "Low-volume operational receipts; under Coinbase small-business onboarding thresholds.",
    sourceOfFunds: "Client service payments for emergency response dispatch and patrol operations.",
    website: process.env.COINBASE_BUSINESS_WEBSITE || "",
    taxId: process.env.COINBASE_BUSINESS_TAX_ID || "",
  };
}

export function formatBusinessProfileForSignup(profile: CoinbaseBusinessProfile): string {
  const lines = [
    "=== Coinbase Business Signup Profile ===",
    `legal_name: ${profile.legalName}`,
    `dba_name: ${profile.dbaName}`,
    `entity_type: ${profile.entityType}`,
    `industry: ${profile.industry}`,
    `business_email: ${profile.businessEmail}`,
    `phone: ${profile.phone}`,
    `country: ${profile.country}`,
    `state: ${profile.state}`,
    `city: ${profile.city}`,
    `address: ${profile.address}`,
    `use_case: ${profile.useCase}`,
    `expected_volume: ${profile.expectedVolume}`,
    `source_of_funds: ${profile.sourceOfFunds}`,
    `website: ${profile.website}`,
    `tax_id: ${profile.taxId}`,
  ];
  return lines.join("\n");
}

export function signupChecklist(): string {
  const profile = getBusinessProfile();
  const missing: string[] = [];
  if (!profile.phone) missing.push("phone");
  if (!profile.address) missing.push("address");
  if (!profile.website) missing.push("website");
  if (!profile.taxId) missing.push("tax_id");

  const lines = [
    "=== Coinbase Business Signup Checklist ===",
    `Profile: ${profile.legalName} (${profile.dbaName})`,
    `Email: ${profile.businessEmail}`,
    `Entity: ${profile.entityType} / ${profile.state}`,
    "",
    missing.length === 0
      ? "Ready to start signup."
      : `Missing before signup: ${missing.join(", ")}`,
  ];
  return lines.join("\n");
}
