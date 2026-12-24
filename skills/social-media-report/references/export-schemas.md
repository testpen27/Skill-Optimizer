# Export Schemas and Current Metric Definitions

Last checked against platform documentation: **23 December 2026**. Platforms rename
and redefine metrics every year. Re-check this file when a new export does not match
it, and at least once a year.

This file does two jobs:

1. It tells `scripts/prepare_data.py` which export columns map to which metric. The
   script reads the tables below directly, so **adding an alias here is all it takes**
   for the script to recognise it. Keep the table layout: field, aggregation, aliases
   in backticks, definition.
2. It gives the definition to print in the report glossary. Use the platform's own
   current name and definition, not last year's.

Aggregation tells the script how to roll daily rows into a period: `sum` adds them,
`mean` averages them (weighted by the platform's main volume metric when present),
`last` takes the final value in the period (running totals such as total followers).

**Naming in the report.** Use the platform's current name when the export uses it. When
an export still carries an older label that measures something slightly different
(`Reach` or `Accounts Reached` rather than Viewers, `Impressions` or `Plays` rather
than Views), print the label the export used, and add one data note giving the current
name and saying the two can differ. Do not relabel old data as the new metric.

Column headers are matched case-insensitively, ignoring punctuation and units in
brackets. The header lists are best-effort: no platform publishes its export headers.
The definitions are from official documentation unless marked otherwise.

## Facebook

Source: Meta Business Suite and Creator/Business Dashboard exports (the dashboard was
called Professional Dashboard before 2026).

| Canonical field | Aggregation | Column names / aliases | Current definition |
|---|---|---|---|
| Date | date | `Date`, `Day` | |
| Views | sum | `Views`, `Post Views`, `Plays`, `Media Views`, `Impressions` | Times content was played or displayed. Reels count from 1 ms of play; photos and text count when on screen. Repeat views count. |
| Viewers | sum | `Viewers`, `Unique Viewers`, `Reach`, `Accounts Reached` | Accounts that viewed content at least once. Meta labels it an estimate. Replaces Reach. |
| Interactions | sum | `Interactions`, `Content Interactions`, `Engagement`, `Engagements`, `Post Engagements`, `Reactions, Comments and Shares` | Reactions, comments and shares. Meta does not publish the exact composition of "Content interactions"; saves are reported separately. |
| Follows | sum | `Follows`, `New Follows` | Times accounts followed the Page (gross, before unfollows). |
| Unfollows | sum | `Unfollows` | Times accounts unfollowed the Page. |
| Net follows | sum | `Net Follows`, `Net Followers` | Follows minus unfollows. Never treat as gross follows. |
| Visits | sum | `Visits`, `Page Visits`, `Facebook Visits`, `Facebook Page Visits`, `Page Views` | Times the Page was visited. |
| Link clicks | sum | `Link Clicks` | Clicks on links in content. |
| 3-second video views | sum | `3-Second Video Views`, `3-Second Views` | Video plays of at least 3 seconds. |
| 1-minute video views | sum | `1-Minute Video Views`, `1-Minute Views` | Video plays of at least 1 minute. |
| Watch time | sum | `Watch Time`, `Minutes Viewed` | Total time content was played. |
| Approximate earnings | sum | `Approximate Earnings`, `Earnings`, `Revenue`, `Estimated Earnings` | Content Monetization earnings. |
| Qualified views | sum | `Qualified Views` | Views that count toward earnings (a reel view qualifies after 5 seconds). |
| Legacy page likes | sum | `Page Likes`, `Page Unlikes` | Retired. Pages now have followers only. Do not use as follows. |

What changed, and what to do about it:

- **Views replaced Impressions** (dashboard from October 2024; API `page_impressions*`
  retired 15 November 2025). An `Impressions` column in an old export is the nearest
  equivalent, but Views run higher because repeat views count. Say so in the data
  notes if a comparison spans the switch.
- **Viewers replaced Reach** (API reach metrics retired mid-2026; Reach reported
  removed from Business Suite on 31 October 2026, per third-party reports of the
  in-app notice). Meta states Viewers values can differ from Reach. If the compared
  periods mix a `Reach` column and a `Viewers` column, say so and do not present the
  change between them as performance.
- **Page likes are gone.** Pages show followers only. `Page Likes` is not a follows
  count.
- **Monetization is one program.** In-stream ads, Ads on Reels and the Performance
  bonus ended on 31 August 2025 and became Facebook Content Monetization. Report
  Approximate earnings and Qualified views. Stars remain a separate source.

Facebook often supplies several files for one period: the daily export, a content
breakdown (Photo, Video, Reel, Text, Story, Live) and an earnings file. Reconcile the
breakdown and earnings against the daily totals and disclose the result.

## Instagram

Source: Instagram Insights and Meta Business Suite exports.

| Canonical field | Aggregation | Column names / aliases | Current definition |
|---|---|---|---|
| Date | date | `Date`, `Day` | |
| Views | sum | `Views`, `Total Views`, `Plays`, `Impressions`, `Video Views` | Times content was played or displayed. A reel view counts each time it starts to play or replays. |
| Viewers | sum | `Viewers`, `Total Viewers`, `Reach`, `Accounts Reached` | Unique accounts that saw content at least once. Meta labels it an estimate. |
| Interactions | sum | `Interactions`, `Total Interactions`, `Engagement`, `Likes + Comments + Shares + Saves` | Likes, comments, saves and shares, net of removals. |
| Likes | sum | `Likes` | |
| Comments | sum | `Comments` | |
| Shares | sum | `Shares` | |
| Saves | sum | `Saves`, `Saved` | |
| Reposts | sum | `Reposts` | Reposts minus deleted reposts. Reported separately; not part of Interactions. |
| Accounts engaged | sum | `Accounts Engaged` | Unique accounts that interacted with content. Estimate. |
| Follows | sum | `Follows`, `New Followers`, `Followers`, `Follows and Unfollows` | New follows. Accounts that stopped following are not subtracted. |
| Unfollows | sum | `Unfollows` | |
| Total followers | last | `Total Followers`, `Follower Count` | Followers at the end of the period. |
| Profile visits | sum | `Profile Visits`, `Profile Views`, `Profile Activity` | Visits to the profile. |
| Link clicks | sum | `Link Clicks`, `Website Clicks`, `Profile Links Taps`, `Link Taps` | Taps on profile or story links. |
| Watch time | sum | `Watch Time` | Reels only. |
| Average watch time | mean | `Average Watch Time` | Reels only: watch time divided by initial views. |
| Skip rate | mean | `Skip Rate`, `Reels Skip Rate` | Reels only: share of views skipped within the first 3 seconds. In development. |

What changed, and what to do about it:

- **Views replaced Impressions and Plays** (API from 21 January 2025, all versions by
  21 April 2025). Treat an old `Impressions` or `Plays` column as Views and note that
  the series is not strictly comparable across April 2025.
- **Viewers is replacing Reach** (API `viewers` added 14 December 2026, with the
  instruction "Use viewers instead of reach"). Values can differ. Do not join Reach
  and Viewers in one trend line.
- **Interactions were recounted on 14 December 2026.** Meta says not to compare
  account-level values from before and after that date directly. A December 2026
  report, and any comparison that spans that date, needs this in the data notes.
- **Reposts** are a separate metric since 3 December 2025. Do not add them to
  Interactions.
- **Follows are gross.** A total-follower series only exists from 7 July 2026.

Content types: Post (includes carousels), Reel, Story, Live. Keep Carousel as its own
segment only if the export labels it separately.

## TikTok

Source: TikTok Studio analytics download (desktop web; separate Overview, Content and
Followers files; up to 365 days per download, 60 on some accounts).

TikTok's own help pages could not be opened when this file was last checked. The
definitions below come from 2026 third-party guides that quote TikTok. Treat them as
likely, not confirmed.

| Canonical field | Aggregation | Column names / aliases | Current definition |
|---|---|---|---|
| Date | date | `Date` | Dates are in UTC. |
| Post views | sum | `Post Views`, `Video Views`, `Views`, `Vid Plays` | Plays of posts in the period, including photo posts. Counts plays, not people. |
| Total viewers | sum | `Total Viewers`, `Viewers`, `Reached Audience`, `Reach`, `Unique Viewers` | Unique users who saw a post. Formerly Reached audience. |
| Profile views | sum | `Profile Views` | Times the profile was viewed. |
| Likes | sum | `Likes`, `Hearts` | |
| Comments | sum | `Comments` | |
| Shares | sum | `Shares` | Includes sends to friends inside TikTok. |
| Favorites | sum | `Favorites`, `Saves`, `Post Favorites` | Times a post was added to favorites. |
| Reposts | sum | `Reposts`, `Repost Count` | Not a native TikTok analytics metric; see below. |
| Follows | sum | `Follows`, `New Follows`, `New Followers`, `Gross Follows` | New followers (gross unless the export says net). |
| Net followers | sum | `Net Followers`, `Net New Followers`, `Follower Growth` | Increase or decrease in followers over the period. Net by definition. |
| Total followers | last | `Total Followers` | Followers at the end of the period. |
| Total play time | sum | `Total Play Time`, `Total Time Watched` | |
| Average watch time | mean | `Average Watch Time`, `Avg. Watch Time` | |
| Watched full video | mean | `Watched Full Video`, `Full Video Watched Rate`, `Finish Rate`, `Video Completion Rate`, `Completion Rate` | Share of viewers who watched to the last few seconds. |
| Retention rate | mean | `Retention Rate`, `Avg Watch %`, `Average Percentage Watched` | Average share of the video watched. Not the same as Watched full video. |
| Qualified views | sum | `Qualified Views` | Creator Rewards only. Never use as the views denominator. |
| Estimated rewards | sum | `Estimated Rewards`, `Rewards` | Creator Rewards only. An estimate. |

Notes:

- **Post views** is the current label for what was Video views. Both appear in 2026.
- **Reposts and Shares are different features.** A repost appears on the reposter's
  profile; a share does not. TikTok's own analytics do not appear to report a repost
  count, so a `Reposts` column usually comes from a third-party tool or manual entry.
  When a file has Reposts and no Shares, ask where the column came from and whether
  shares were left out. Do not report shares as zero. When both are present, include
  both in interactions and state the composition in the data notes.
- **Gross and net follows.** `Follows` or `New Follows` with no unfollow figure is a
  gross count. `Net followers` is already net.
- Data for the last one to two days of a download can still change.

## YouTube

Source: YouTube Studio Insights (called Analytics before November 2026), Advanced
Mode export. Exports hold at most 500 rows.

| Canonical field | Aggregation | Column names / aliases | Current definition |
|---|---|---|---|
| Date | date | `Date` | |
| Views | sum | `Views` | Counted the moment a video starts to play, in every format, plus estimated TV co-viewers. |
| Engaged views | sum | `Engaged Views` | Views that went past the first frame or began with a click. Excludes co-views. The basis for earnings, CTR, average view duration and unique viewers. |
| Watch time (hours) | sum | `Watch Time (Hours)`, `Watch Time` | Time viewers watched, including co-views. |
| Average view duration | mean | `Average View Duration` | Average time watched among those who stayed. Calculated from engaged views. |
| Average percentage viewed | mean | `Average Percentage Viewed` | Average share of a video watched per playback. |
| Stayed to watch | mean | `Stayed to Watch` | Shorts: share of plays that continued past the first seconds. |
| Thumbnail impressions | sum | `Thumbnail Impressions`, `Impressions` | Times a thumbnail was shown for more than 1 second with at least 50% visible. |
| Thumbnail impressions CTR | mean | `Thumbnail Impressions Click-Through Rate`, `Impressions Click-Through Rate`, `Impressions CTR` | How often viewers watched after seeing a thumbnail. |
| Subscribers gained | sum | `Subscribers Gained` | |
| Subscribers lost | sum | `Subscribers Lost` | |
| Net subscribers | sum | `Subscribers` | Gained minus lost. |
| Unique viewers | sum | `Unique Viewers` | Estimated people who watched. Calculated from engaged views; excludes co-viewers. |
| Likes | sum | `Likes` | |
| Comments | sum | `Comments` | |
| Shares | sum | `Shares` | Shares through the Share button. |
| Estimated revenue | sum | `Estimated Revenue`, `Your Estimated Revenue` | Net revenue from all YouTube sources. Monetized channels only. |
| RPM | mean | `RPM` | Revenue per 1,000 engaged views. |

What changed, and what to do about it:

- **Views were redefined three times.** Shorts views count every play or replay with
  no minimum watch time since 31 March 2025. All formats count from the first frame
  since the change announced on 27 August 2026. Views and watch time include TV
  co-views since 16 November 2026. A comparison that spans any of these dates is not
  like for like on Views.
- **Use Engaged views for trends across those dates**, for the engagement-rate
  denominator, and for anything about earnings. YouTube Partner Program earnings are
  based on engaged views, not Views. Never treat `Views` and `Engaged views` as the
  same column.
- **Impressions are now called Thumbnail impressions.**
- **Use YouTube's own CTR column.** Do not recompute it as views ÷ impressions: many
  views do not start from a thumbnail.
- The "Views (Co-viewed)" figure leaves Advanced Mode in May 2027.

## When a file does not match

1. Run `scripts/prepare_data.py`. It lists every column as matched, unmatched or
   ambiguous.
2. **Use judgment before asking.** "Vid Plays" for views and "Hearts" for likes are
   safe inferences. Ask only when two different metrics are both plausible, or when a
   wrong guess would misreport a distinct feature (Reposts and Shares on TikTok).
   Asking about every renamed column teaches the reader to ignore the questions.
3. If the unclear column is central to the report (views, interactions, revenue), ask.
4. If it is incidental and maps to nothing this skill computes, list it in the data
   notes as "not used in this report". Do not drop it silently.
5. Add the new alias to the table above so it is recognised next time.
