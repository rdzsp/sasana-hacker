-- Runs automatically on first boot via MySQL's /docker-entrypoint-initdb.d
-- mechanism. Deliberately the *only* table in this database, same as the
-- (non-blind) SQL Injection lab's "risetama" database.

CREATE TABLE IF NOT EXISTS publications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  author VARCHAR(100) NOT NULL,
  category VARCHAR(100) NOT NULL,
  published_date DATE NOT NULL,
  summary VARCHAR(500) NOT NULL,
  body TEXT NOT NULL
);

INSERT INTO publications (title, author, category, published_date, summary, body) VALUES
(
  'Navigating Indonesia''s Personal Data Protection Law: A Compliance Checklist',
  'Raden Aditya Kusuma, S.H., LL.M.',
  'Data Privacy',
  '2026-03-02',
  'A practical checklist for businesses bringing their data handling practices into line with Indonesia''s PDP Law ahead of enforcement deadlines.',
  'With enforcement of Indonesia''s Personal Data Protection Law now in full effect, businesses operating in the country face mandatory data protection officer appointments, breach notification within 72 hours, and cross-border transfer restrictions. This checklist walks through the eight most commonly missed compliance requirements we encounter in client audits, ranked by enforcement risk, along with a suggested 90-day remediation timeline for organizations that are still catching up.'
),
(
  'Employment Contract Reform: What Employers Need to Know in 2026',
  'Dewi Anggraini, S.H.',
  'Employment Law',
  '2026-01-18',
  'A summary of recent amendments affecting fixed-term contracts, severance calculations, and outsourcing arrangements.',
  'Recent amendments to Indonesia''s employment regulations have narrowed the permissible use of fixed-term contracts and revised the severance pay formula for redundancy terminations. Employers using third-party outsourcing arrangements should also review their contracts against the updated core-versus-non-core business activity test, which now carries stricter documentation requirements. We recommend a full contract audit before the next renewal cycle to avoid retroactive liability.'
),
(
  'Cross-Border M&A in ASEAN: Regulatory Pitfalls to Avoid',
  'Raden Aditya Kusuma, S.H., LL.M.',
  'Corporate & M&A',
  '2025-11-09',
  'Common regulatory missteps we see in cross-border acquisitions across Indonesia, Vietnam, and Singapore, and how to structure around them.',
  'Cross-border transactions in ASEAN frequently stall over foreign ownership caps, competition clearance timelines, and inconsistent beneficial-ownership disclosure requirements between jurisdictions. This piece walks through the three deal structures we most often recommend to clients acquiring targets with operations spanning Indonesia, Vietnam, and Singapore, along with a comparison of typical regulatory clearance timelines in each market.'
),
(
  'Intellectual Property Enforcement for Digital Startups',
  'Farah Nabila, S.H., M.Kn.',
  'Intellectual Property',
  '2025-08-27',
  'A practical guide to trademark and copyright enforcement options available to early-stage technology companies.',
  'Early-stage technology companies often delay IP registration until after a dispute has already begun, which significantly weakens available remedies. This guide outlines the registration timeline founders should follow from incorporation onward, the difference between civil and criminal enforcement pathways under Indonesian copyright law, and when a cease-and-desist letter is likely to be more effective than immediate litigation.'
),
(
  'Dispute Resolution Trends: Arbitration vs. Litigation in Indonesia',
  'Dewi Anggraini, S.H.',
  'Dispute Resolution',
  '2025-05-14',
  'A comparison of arbitration and court litigation outcomes for commercial disputes handled by our firm over the past three years.',
  'Analyzing 45 commercial disputes handled by our firm over the past three years, arbitration clauses resulted in resolution roughly 40% faster than equivalent matters litigated in court, though enforcement of arbitral awards against local subsidiaries still occasionally required supplementary court proceedings. This report recommends specific arbitration institution and seat clauses for cross-border commercial contracts based on enforcement track record.'
);
