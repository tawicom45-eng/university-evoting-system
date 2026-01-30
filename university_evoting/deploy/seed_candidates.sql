BEGIN;

-- Ensure base election exists
WITH existing_election AS (
    SELECT id FROM elections WHERE title = '2026 Student Council Elections' LIMIT 1
),
inserted_election AS (
    INSERT INTO elections (id, title, description, status, start_at, end_at, created_by, created_at, updated_at)
    SELECT gen_random_uuid(),
           '2026 Student Council Elections',
           'University-wide student council elections for 2026.',
           'open',
           TIMESTAMPTZ '2026-02-01 08:00:00+00',
           TIMESTAMPTZ '2026-02-15 17:00:00+00',
           NULL,
           NOW(),
           NOW()
    WHERE NOT EXISTS (SELECT 1 FROM existing_election)
    RETURNING id
),
election AS (
    SELECT id FROM inserted_election
    UNION ALL
    SELECT id FROM existing_election
    LIMIT 1
),
positions_input AS (
    SELECT * FROM (VALUES
        (1, 'Chairperson'),
        (2, 'Vice Chairperson'),
        (3, 'Secretary General'),
        (4, 'Assistant Secretary'),
        (5, 'Treasurer'),
        (6, 'Organizing Secretary'),
        (7, 'Academics Representative'),
        (8, 'Sports Representative')
    ) AS t(display_order, name)
),
inserted_positions AS (
    INSERT INTO positions (id, election_id, name, description, display_order, max_winners, created_at)
    SELECT gen_random_uuid(),
           (SELECT id FROM election),
           p.name,
           p.name || ' position for the 2026 Student Council.',
           p.display_order,
           1,
           NOW()
    FROM positions_input p
    ON CONFLICT (election_id, name) DO NOTHING
    RETURNING id, name, display_order, election_id
),
positions_cte AS (
    SELECT id, name, display_order, election_id FROM inserted_positions
    UNION ALL
    SELECT id, name, display_order, election_id
    FROM positions
    WHERE election_id = (SELECT id FROM election)
),
selected_students AS (
    SELECT id AS user_id,
           full_name,
           row_number() OVER (ORDER BY full_name, institution_id) AS rn
    FROM users
    WHERE role = 'student' AND is_active = TRUE
    LIMIT 50
)
INSERT INTO candidates (id, election_id, position_id, user_id, status, manifesto, photo_url, submitted_at, reviewed_by, reviewed_at, reason)
SELECT gen_random_uuid(),
       (SELECT id FROM election),
       p.id,
       s.user_id,
       'approved',
       'I am running for ' || p.name || ' to improve student services, transparency, and inclusion across campus. I will deliver practical results for our community.',
       'https://picsum.photos/seed/' || s.user_id::text || '/320/320',
       NOW(),
       NULL,
       NULL,
       NULL
FROM selected_students s
JOIN positions_cte p
  ON ((s.rn - 1) % 8) = (p.display_order - 1)
ON CONFLICT DO NOTHING;

-- Allow staff to vote in this election (eligibility rule)
INSERT INTO election_eligibility_rules (id, election_id, applies_to_role, department_id, min_year_of_study, max_year_of_study, created_at)
SELECT gen_random_uuid(), (SELECT id FROM election), 'staff', NULL, NULL, NULL, NOW()
ON CONFLICT DO NOTHING;

-- Ensure QR slugs set for all candidates (if column exists)
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name='candidates' AND column_name='qr_slug'
  ) THEN
    UPDATE candidates
      SET qr_slug = gen_random_uuid()
      WHERE qr_slug IS NULL;
  END IF;
END;
$$;

COMMIT;
