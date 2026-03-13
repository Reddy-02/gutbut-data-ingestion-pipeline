# Trust Score System Design

## Scoring Function

The final score is in the range [0, 1] and is computed as:

Trust Score =
0.25 * author_credibility +
0.20 * citation_count +
0.20 * domain_authority +
0.20 * recency +
0.15 * medical_disclaimer_presence - abuse_penalty

Weights are tuned to prioritize source identity and quality signals while still accounting for freshness and safety context.

## Factor Definitions

- author_credibility
  - Missing author: low score.
  - Generic identities (admin, guest, anonymous): penalized.
  - PubMed authors and multi-author content receive boosts.
- citation_count
  - Uses explicit citation count when available.
  - Falls back to approximate text signals (`[` markers, `et al`).
- domain_authority
  - Uses known trusted-domain map.
  - Gives strong scores to government/education domains.
- recency
  - Converts published date to age buckets.
  - Missing date receives conservative low score.
- medical_disclaimer_presence
  - PubMed is treated as high-trust scientific source.
  - Non-PubMed content is rewarded when medical disclaimer language exists.

## Edge Case Handling

- Missing metadata
  - Missing author/date lowers factor scores and applies penalties.
- Multiple authors
  - Multi-author entries are rewarded with a small credibility bonus.
- Non-English content
  - Language is detected in scrapers and preserved in output.
- Transcript unavailable
  - YouTube falls back to description text.
- Long articles
  - Content is always chunked with size-bounded chunking logic.

## Abuse Prevention Logic

- Fake authors
  - Penalize generic identities and unknown anonymous labels.
- SEO spam blogs
  - Penalize suspicious domains and repetitive promotional text patterns.
- Misleading medical content
  - Penalize medical claims in non-PubMed sources lacking disclaimers.
- Outdated information
  - Recency curve sharply lowers score for older content.

## Output Contract

Each source output object contains:

- source_url
- source_type
- author
- published_date
- language
- region
- topic_tags
- trust_score
- content_chunks
