-- Runs automatically on first boot via MySQL's /docker-entrypoint-initdb.d
-- mechanism. Deliberately the *only* table in this database — the SQL
-- Injection lab's impact comes from UNION-based enumeration against
-- information_schema / @@version / current_user(), not from a second,
-- more "interesting" table.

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
  'Digital Transformation Trends in Southeast Asia 2026',
  'Dr. Amara Wibisono',
  'Technology & Strategy',
  '2026-02-14',
  'A regional survey of how enterprises across Indonesia, Vietnam, and the Philippines are prioritizing cloud migration and AI adoption over the next three years.',
  'Our 2026 survey of 340 enterprises across Southeast Asia finds that cloud migration budgets have grown 28% year-over-year, with AI-assisted operations now cited as the top strategic priority by 61% of respondents. Indonesia leads regional adoption of hybrid-cloud architectures, while Vietnam shows the fastest growth in dedicated AI headcount. The report recommends a phased modernization roadmap, starting with data-platform consolidation before layering in machine-learning workloads, and flags talent retention — not budget — as the binding constraint for most organizations surveyed.'
),
(
  'Cybersecurity Maturity Report: Indonesian SMEs',
  'Bimo Santoso',
  'Cybersecurity',
  '2026-01-22',
  'An assessment of security posture across 500 small and medium enterprises, highlighting common gaps in patch management and incident response readiness.',
  'This report benchmarks the cybersecurity maturity of 500 Indonesian SMEs against the NIST Cybersecurity Framework. Only 19% had a documented incident response plan, and just 34% applied critical security patches within 30 days of release. Phishing remained the most common initial access vector reported. The study recommends low-cost, high-impact interventions — mandatory MFA, automated patch management, and quarterly tabletop exercises — as the fastest path to closing the maturity gap without large capital investment.'
),
(
  'The Future of Fintech Regulation in ASEAN',
  'Dr. Amara Wibisono',
  'Policy & Regulation',
  '2025-11-30',
  'An analysis of converging regulatory frameworks for digital payments and open banking across ASEAN member states.',
  'As ASEAN member states move toward interoperable digital payment rails, regulatory frameworks are converging around three pillars: open banking data-sharing standards, tiered licensing for e-money issuers, and cross-border settlement guarantees. This paper traces the policy trajectory from Singapore''s early open banking mandates through Indonesia''s and Vietnam''s more recent frameworks, arguing that a common ASEAN passporting regime for licensed fintechs is achievable within five years if data-residency disputes can be resolved multilaterally rather than bilaterally.'
),
(
  'Sustainable Supply Chains: A Post-Pandemic Outlook',
  'Citra Dewanti',
  'Sustainability',
  '2025-09-05',
  'A study of supply chain resilience strategies adopted by manufacturers since 2023, with a focus on nearshoring and supplier diversification.',
  'Drawing on interviews with 60 manufacturing executives, this study finds that supplier diversification — not nearshoring — has been the dominant resilience strategy since 2023, with the median firm now maintaining backup suppliers in at least two additional countries. Sustainability commitments increasingly factor into supplier selection, driven as much by downstream customer requirements as by regulation. The report projects that carbon-intensity disclosure will become a standard supplier-scorecard criterion across the region within two reporting cycles.'
),
(
  'Remote Work Productivity: A Five-Year Retrospective',
  'Bimo Santoso',
  'Workplace Research',
  '2025-06-18',
  'A longitudinal analysis of productivity and retention metrics across hybrid and fully remote teams from 2021 to 2025.',
  'Tracking 12,000 knowledge workers across 40 companies from 2021 to 2025, this retrospective finds that hybrid arrangements (2-3 in-office days per week) consistently outperformed both fully remote and fully in-office setups on retention, while showing no statistically significant productivity difference from fully remote work. The strongest predictor of team performance was not location policy but manager communication cadence, suggesting that the years-long debate over office attendance has largely obscured a more actionable lever for organizations.'
);
