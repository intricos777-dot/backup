#!/usr/bin/env tsx
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { getBusinessProfile, signupChecklist } from "./business-profile.js";

function printForm() {
  const p = getBusinessProfile();
  console.log("=== Coinbase Business Signup Form ===");
  console.log(`Legal Business Name: ${p.legalName}`);
  console.log(`DBA Name: ${p.dbaName}`);
  console.log(`Entity Type: ${p.entityType}`);
  console.log(`Industry: ${p.industry}`);
  console.log(`Business Email: ${p.businessEmail}`);
  console.log(`Phone: ${p.phone || "(fill in)"}`);
  console.log(`Country: ${p.country}`);
  console.log(`State: ${p.state}`);
  console.log(`City: ${p.city}`);
  console.log(`Address: ${p.address || "(fill in)"}`);
  console.log(`Website: ${p.website || "(fill in)"}`);
  console.log(`Tax ID / EIN: ${p.taxId || "(fill in)"}`);
  console.log("");
  console.log("Use Case:");
  console.log(p.useCase);
  console.log("");
  console.log("Expected Volume:");
  console.log(p.expectedVolume);
  console.log("");
  console.log("Source of Funds:");
  console.log(p.sourceOfFunds);
  console.log("");
  console.log(signupChecklist());
}

printForm();
