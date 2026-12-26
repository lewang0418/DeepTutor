# School Learning workload measurements

These are isolated engineering results for [WA15–21 and NFR28](../planning-artifacts/prd.md#performance). See the [integration record](school-verification.md) for the corresponding builds, separate outage checks, access tests and role changes. Real provider timing, phone hardware and family acceptance are [open](school-pilot-checks.md).

## Conditions and procedure

- The client and server used the same Apple M3 Ultra with 96 GB of RAM on macOS 26.4.1. Playwright drove headless Chromium 147.0.7727.15 with a 1440 × 900 viewport, touch enabled and the modern light layout. Each trial started with a clean browser cache. The production web build and a single FastAPI worker communicated over loopback. SQLite used a private disposable copy of the household store.
- Each trial restored the same encrypted synthetic household snapshot into an empty home with current policy checks. A parent explicitly re-enabled exercise help only for the loopback test responder. Each child already had assessed work plus a different resumable six-question assignment. Both used the same approved Finnish Grade 4 fraction material and different due dates. The import used the same generated printed page 42.
- `fixture-tutoring` was a deterministic HTTP responder with a 25 ms delay. The recorded responder times include local handling. The WA18 clock also includes the client, server, validation and rendering. This checks the explanation path. An authorised model run is still required to establish real service latency.
- Each set ran 20 single-user trials and then 20 family trials. In a single trial the learner finished and closed the session before the parent imported the page and opened the overview. In the family run two separate signed learners resumed and submitted while a parent opened the overview and started the import in another tab. The parent page stayed open through refresh.
- Times below are milliseconds. For each operation and role, sort all 20 timings and take the 19th. Keep both children separate. A failed trial invalidates the run and requires a complete new set after a fix. The responder row in the raw family data lists both requests per trial in completion order.
- Every submission was sent twice with the same submission ID. The retry returned the same attempt ID and no repeated effects. A fresh read confirmed exactly one saved response. The parent view and API each had to show one of six for the right child with the correct assistance classification, and exclude the sibling's assignment. The family check required an automatic update within 12.7 seconds. Separate time-control tests cover overlapping devices, expired connections, enforced stops and explicit extensions.

| Operation | Measured interval |
|---|---|
| WA15 | Navigate to Today through the first visible and enabled **Jatka** control for the scheduled assignment. |
| WA16 | Select **Jatka** through the resumed question and answer form for the same session. |
| WA17 | Select **Tarkista** through visible local feedback. |
| WA18 | Select **Selitä lisää** after a hint through the first approved Finnish explanation. |
| WA19 | Enter an answer through visible **Tallennettu**, then verify the draft by reading the session. |
| WA20 | Receive HTTP 202 through a visible queued, processing or ready status. Wait for review readiness as a separate assertion. |
| WA21 | Navigate to the overview through visible assessed results for both expected profiles. Use [the dashboard timer](../../web/tests/e2e/fixtures/school-wa21.ts). |

During rehearsal the runner navigated to a blank origin between roles. Chromium denied its storage initialiser twice. That rehearsal failed. Closing each context between roles fixed the runner. A fresh rehearsal passed in both modes before the measured sets.

## Epic 7 before review fixes

This comparison preceded the changes to ungraded coverage, correction evidence, opt-outs and revision links. Production web build `VIPGipVwXMZmn5wDD3Hzf`. No measured errors or timeouts. All 20 single and 40 concurrent learner submissions survived replay exactly once. No update appeared under the wrong child.

| Operation | Single | Family, child A | Family, child B | Family, parent | Limit |
|---|---:|---:|---:|---:|---:|
| WA15 Open Today | 374.8 | 898.1 | 897 | — | 3000 |
| WA16 Resume a loaded lesson | 169.8 | 267.1 | 271.6 | — | 1000 |
| WA17 Show feedback | 97 | 134.7 | 140.6 | — | 1000 |
| WA18 Show explanation | 858.7 | 851.1 | 863 | — | 5000 |
| WA19 Confirm a draft | 868 | 874.3 | 873.1 | — | 2000 |
| WA20 Show import status | 62.5 | — | — | 106.5 | 2000 |
| WA21 Open family overview | 336.4 | — | — | 653.7 | 3000 |

Single-user responder · 20 requests. 95th percentile 30.78 ms.

Family responder · 40 requests. 95th percentile 34.12 ms.

<details>
<summary>Trial times in run order (ms)</summary>

| Operation | All measured times |
|---|---|
| Family parent WA20 | 59, 52.9, 105.8, 290, 49.6, 69.2, 105.1, 45.4, 98.5, 46, 51.1, 46, 106.5, 45, 49.2, 90.3, 59.9, 69.9, 58.5, 60.7 |
| Family parent WA21 | 635.6, 602, 661.1, 617.8, 613.2, 588.4, 617.4, 653.7, 606.2, 624.3, 607.3, 595.8, 628.8, 608.4, 626.5, 605.1, 619.3, 625.7, 622, 637 |
| Family A WA15 | 860.2, 896.2, 876.2, 862.8, 894.3, 877.4, 893.4, 887.1, 858.4, 902.1, 896.3, 891.5, 891.8, 888.7, 896.1, 890.3, 898.1, 878, 885.3, 876.4 |
| Family A WA16 | 246.3, 259.7, 250.9, 244.3, 248.9, 268.9, 265.3, 260, 255.9, 263.7, 259.8, 267.1, 261.8, 251.9, 258.4, 257.1, 265.4, 255.4, 249.5, 250 |
| Family A WA17 | 97.6, 86.7, 78.4, 128.2, 80, 84.6, 134.7, 93.3, 136.4, 74.8, 92, 99.1, 88.5, 76.7, 130.1, 74.9, 74.8, 78.7, 120.8, 77.9 |
| Family A WA18 | 350.6, 844.1, 839.9, 851.1, 827.9, 822.1, 848.8, 837.7, 846.8, 841.1, 841.3, 835.5, 822.5, 838.9, 851, 840.6, 850.9, 870, 850.5, 348 |
| Family A WA19 | 852.2, 856.5, 849.7, 857.6, 848.9, 845.9, 859.5, 874.3, 865, 855.8, 863.1, 857.8, 831.9, 849.3, 864.1, 855, 877.9, 860.5, 860.4, 854.5 |
| Family B WA15 | 884.5, 897, 876.6, 865.6, 894.7, 877.8, 894, 886, 878.8, 901.3, 897, 892.1, 892.5, 861.1, 895.4, 874.9, 896.7, 876.6, 883.9, 862.5 |
| Family B WA16 | 179.4, 259.7, 251, 257.2, 253.8, 269, 289.3, 266, 238.6, 262.4, 271, 267.1, 258.8, 271.6, 266.6, 253, 269.9, 257, 251.3, 264.5 |
| Family B WA17 | 90, 107, 93.2, 82.9, 82.2, 74.9, 133.7, 140.6, 93.4, 121, 91.5, 78.7, 95.4, 121.3, 90, 107.6, 132.6, 111.8, 94.8, 229.2 |
| Family B WA18 | 842.3, 841.7, 831.4, 841.3, 323.5, 855.9, 846.3, 835.8, 832.1, 840.9, 824.6, 341.4, 863, 843.7, 849.9, 847.9, 849.5, 868.2, 860.1, 857.7 |
| Family B WA19 | 859.8, 857.1, 837.1, 858.8, 859.9, 851.6, 847.5, 873.1, 869.7, 858.9, 849.8, 848.7, 853, 869.2, 867.8, 873, 876.2, 858.9, 856.9, 858.2 |
| Family provider | 30.32, 32.09, 29.28, 31.4, 30.56, 32.48, 27.52, 31.29, 30.98, 32.81, 32.51, 27.91, 34.34, 33.81, 32.92, 33.44, 30.73, 32.7, 29.19, 31.57, 32.75, 33.27, 30.97, 32.47, 36.28, 30.16, 30.86, 32.84, 26.12, 30.33, 34.12, 33.6, 26.68, 30.79, 28.59, 32.2, 30.66, 30.88, 32.84, 32.24 |
| Single parent WA20 | 49.4, 57.6, 62.5, 40.3, 73.1, 49.1, 51.2, 52.9, 39.9, 52.9, 50.1, 52.8, 54.8, 49.2, 44.7, 44.9, 59, 54.7, 58.1, 43.6 |
| Single parent WA21 | 321.1, 307.9, 325.4, 324.9, 331.2, 352.8, 315, 317.4, 317.8, 318.9, 320.4, 330.3, 321.3, 321.1, 330.3, 304.3, 308.5, 336.4, 335.3, 320.6 |
| Single A WA15 | 346.3, 349.5, 344.2, 347.4, 355.2, 346.2, 347.6, 339.9, 377.6, 348.4, 344.4, 350.5, 351.3, 342.9, 374.8, 346.1, 342.7, 357.2, 352.6, 352.1 |
| Single A WA16 | 144.7, 169.8, 151.8, 169.1, 145.6, 153, 149.3, 152.3, 152.3, 166.3, 149, 144.7, 144.8, 143.1, 148.6, 159.4, 148.3, 152.9, 173.3, 140.1 |
| Single A WA17 | 82.3, 97.2, 90.8, 89.5, 87.4, 89.9, 81.8, 78.6, 88.3, 96, 78.4, 91.2, 93, 89.6, 94.7, 78.6, 79, 97, 96.3, 76.6 |
| Single A WA18 | 341.6, 349.9, 331.9, 344.7, 858.9, 327.1, 334.3, 328.9, 327.7, 331.9, 336.2, 329.6, 335, 327, 341.6, 332.3, 342.6, 345.3, 858.7, 326.9 |
| Single A WA19 | 856.1, 856.1, 865.1, 859.8, 869.6, 866.9, 864.3, 849.9, 865.4, 862.3, 858.7, 858.7, 859.8, 856, 860.4, 868, 852.5, 864.8, 867.9, 862.3 |
| Single provider | 25.63, 30.59, 30.57, 30.58, 27.36, 30.58, 29.8, 30.57, 30.78, 30.66, 30.7, 30.57, 30.58, 29.77, 30.69, 30.54, 30.67, 31.05, 26.36, 30.6 |

</details>

## Epic 7 after review fixes

The corrected candidate reran the complete set from the same fixture. Production web build `B5gt60dMYe5odrwOMZlTc`. No measured errors or timeouts. All 20 single and 40 concurrent learner submissions survived replay exactly once. No update appeared under the wrong child.

| Operation | Single | Family, child A | Family, child B | Family, parent | Limit |
|---|---:|---:|---:|---:|---:|
| WA15 Open Today | 353.4 | 905.8 | 898.2 | — | 3000 |
| WA16 Resume a loaded lesson | 183.1 | 270.2 | 269.8 | — | 1000 |
| WA17 Show feedback | 95.9 | 145.2 | 120.3 | — | 1000 |
| WA18 Show explanation | 856.8 | 857.2 | 863.7 | — | 5000 |
| WA19 Confirm a draft | 878.8 | 870.8 | 874.4 | — | 2000 |
| WA20 Show import status | 69 | — | — | 107.7 | 2000 |
| WA21 Open family overview | 334.3 | — | — | 655.5 | 3000 |

Single-user responder · 20 requests. 95th percentile 30.73 ms.

Family responder · 40 requests. 95th percentile 37.83 ms.

<details>
<summary>Trial times in run order (ms)</summary>

| Operation | All measured times |
|---|---|
| Family parent WA20 | 107.7, 45.7, 55.9, 61.9, 55.1, 108.7, 102.3, 71, 48.3, 44.6, 98.5, 51, 51.4, 40, 62.8, 47.9, 102.2, 60.5, 60.6, 98.9 |
| Family parent WA21 | 670, 614.7, 609.8, 620, 646.1, 636.7, 630.1, 628.9, 623.3, 649.7, 629.1, 655.5, 624.1, 627.4, 641.8, 623.6, 629, 621.3, 619.9, 619.6 |
| Family A WA15 | 905.8, 881.9, 869.4, 890, 880.1, 883.3, 873, 876, 887.2, 887.3, 881.5, 865.1, 872.8, 889.3, 891.3, 849, 864.5, 898.9, 856.6, 908.4 |
| Family A WA16 | 248.4, 256.7, 263.1, 268.9, 259.6, 266.1, 253.4, 264.1, 270.2, 251.5, 272.7, 245.6, 265.9, 250.5, 260.5, 253.2, 253.8, 266.5, 264.5, 253.3 |
| Family A WA17 | 91.5, 81.6, 65.9, 80.4, 83, 85, 120.5, 112.5, 135.5, 115.3, 116.6, 79, 89.3, 145.2, 135.6, 97.2, 78.7, 119.2, 73.2, 222 |
| Family A WA18 | 838.1, 847.8, 833.8, 836.4, 850.9, 338.8, 827, 823.5, 829.9, 836.6, 844.5, 849.5, 857.2, 863.6, 824.1, 843.4, 856.5, 827.8, 843.2, 310 |
| Family A WA19 | 845.4, 849.6, 845.4, 859.8, 866.7, 861.4, 863.9, 839, 853.9, 867.2, 872.2, 865.7, 854.9, 860.8, 854.8, 870.1, 870.8, 850.8, 838.6, 853.6 |
| Family B WA15 | 873.4, 881.4, 870, 889.3, 881.1, 882.6, 898.2, 870.6, 886.5, 877.7, 881.9, 863.3, 873.3, 893.1, 876.8, 874.1, 881.1, 898, 870.2, 907.6 |
| Family B WA16 | 275.8, 262.5, 263.4, 268.8, 259.6, 261.2, 190.1, 269.8, 262.4, 261.3, 267.6, 253, 265.3, 262.3, 260.1, 247.1, 254.9, 248.5, 250.5, 254 |
| Family B WA17 | 80.9, 71.8, 95.2, 123.5, 85, 86.2, 112.6, 114.1, 80.3, 84, 79.8, 120.3, 87.1, 89.9, 88.9, 77.5, 86.7, 84.7, 71.7, 86.1 |
| Family B WA18 | 862.7, 327.7, 838.5, 833.1, 830.1, 847.5, 842.7, 869.9, 828.8, 829, 862.8, 843.8, 830.7, 849.6, 838.3, 833, 838.2, 853.6, 863.7, 834.6 |
| Family B WA19 | 860.4, 847.8, 868, 860.1, 829.4, 867.9, 879, 856.1, 855.9, 865.5, 873.2, 847.7, 818.3, 864.8, 868.5, 856.5, 874.4, 848.8, 856.4, 849 |
| Family provider | 27.47, 30.49, 30.8, 32.46, 37.05, 29.96, 30.6, 32.55, 30.03, 30.4, 30.81, 32.78, 27.47, 29.46, 28.37, 31.42, 29.7, 32.33, 30.76, 32.79, 37.83, 31.84, 96.43, 31.85, 30.62, 32.44, 30.9, 32.96, 25.59, 30.39, 96.75, 31.57, 27.91, 30.85, 29.61, 31.06, 30.56, 33.49, 28.49, 27.83 |
| Single parent WA20 | 71.3, 46.4, 44.8, 46.3, 45.1, 45.1, 48, 45, 52.1, 52, 59.8, 59.4, 64.4, 50.8, 55, 50.8, 54.9, 61.6, 69, 59.1 |
| Single parent WA21 | 334.2, 321.8, 329.6, 306.4, 302.1, 322.8, 300.1, 325.2, 319.3, 309.5, 333.5, 334.3, 333.9, 318.9, 330.4, 324.3, 295.5, 325.9, 310.7, 336.6 |
| Single A WA15 | 349.8, 347.8, 351.2, 351.9, 337.8, 350.9, 351.5, 351.9, 349.8, 340.8, 364.5, 347.9, 344.4, 342.8, 347.8, 345.7, 348.7, 339.5, 341.8, 353.4 |
| Single A WA16 | 162.4, 140.1, 150.9, 157.9, 150.6, 149.8, 162.7, 137.4, 154.7, 150.7, 159.4, 141.8, 145.5, 165.6, 183.1, 150.7, 141.3, 153.7, 186.1, 136.4 |
| Single A WA17 | 81.9, 95.9, 76.8, 74.6, 86.2, 91.2, 83.3, 81.4, 87.3, 90.2, 83.6, 82.6, 94.9, 90.7, 90.5, 89.4, 80.6, 96.6, 84.3, 90 |
| Single A WA18 | 341.4, 846.7, 328.8, 332.5, 327.6, 327, 857.8, 331.6, 330.7, 332.1, 324.7, 332.6, 324.5, 322.1, 331.6, 856.8, 357.9, 329.3, 850.6, 339.5 |
| Single A WA19 | 851.3, 864.7, 848.8, 866.7, 878.8, 863.9, 871.9, 860.5, 863.9, 867.9, 860.7, 866.4, 861.5, 860.3, 865.3, 875.9, 885.2, 859.9, 873.6, 862.8 |
| Single provider | 27.52, 30.14, 28.91, 30.64, 30.65, 29.6, 29.98, 30.52, 30.54, 30.73, 30.56, 30.5, 30.53, 30.56, 30.73, 30.65, 30.66, 30.72, 30.4, 30.6 |

</details>

## Epic 8 before the extended type check

The same signed household and approved assignments were restored and upgraded to schema 8 for every trial. This set includes recognition and the aggregate diagnostics. Production web build `5yMdR9HkdJDK3ugOwVTMZ`. No measured errors or timeouts. All 20 single and 40 concurrent learner submissions survived replay exactly once. No update appeared under the wrong child.

| Operation | Single | Family, child A | Family, child B | Family, parent | Limit |
|---|---:|---:|---:|---:|---:|
| WA15 Open Today | 358.6 | 893.5 | 892.8 | — | 3000 |
| WA16 Resume a loaded lesson | 173.3 | 276.8 | 270.2 | — | 1000 |
| WA17 Show feedback | 95.2 | 132 | 133.1 | — | 1000 |
| WA18 Show explanation | 872.4 | 857.6 | 866.9 | — | 5000 |
| WA19 Confirm a draft | 876.3 | 866.5 | 869.8 | — | 2000 |
| WA20 Show import status | 61.2 | — | — | 297 | 2000 |
| WA21 Open family overview | 355.9 | — | — | 672.3 | 3000 |

Single-user responder · 20 requests. 95th percentile 30.7 ms.

Family responder · 40 requests. 95th percentile 37.12 ms.

<details>
<summary>Trial times in run order (ms)</summary>

| Operation | All measured times |
|---|---|
| Family parent WA20 | 297, 43.2, 61.5, 99.5, 44.4, 44.6, 45.2, 53.9, 119.2, 49, 57.4, 43.2, 309, 46.9, 92.1, 43.9, 98.5, 108.2, 54.8, 71.4 |
| Family parent WA21 | 631.6, 603.6, 624.7, 637, 606.8, 581.5, 687.8, 628.3, 647.3, 619.9, 610.5, 612.4, 649.1, 613.4, 672.3, 624.7, 642.5, 670, 614.4, 635.1 |
| Family A WA15 | 899.3, 893.3, 884.7, 885.4, 865.9, 880.3, 893.5, 891.7, 866.9, 865.4, 873.5, 887.3, 883.9, 886, 882.9, 871.3, 855.5, 861.9, 863.3, 882.7 |
| Family A WA16 | 269.6, 263.1, 259.1, 252.3, 260.1, 274.8, 250, 261.1, 274.3, 280, 255.8, 276.8, 240.5, 264.8, 263.4, 261.5, 247.4, 252, 259.7, 272.9 |
| Family A WA17 | 78.9, 84.7, 125.3, 94.6, 87.7, 93.8, 130.2, 132, 88.4, 76.2, 75.2, 119.1, 78.2, 123.5, 86.9, 139.5, 83.9, 75.4, 124.3, 128.3 |
| Family A WA18 | 851.7, 835.5, 857.6, 838.3, 825.5, 851.8, 849.9, 837.1, 823.8, 856.2, 861.5, 837.2, 838.3, 827.4, 833.7, 830.9, 847.7, 851.5, 829.9, 845.6 |
| Family A WA19 | 848.4, 859, 863.9, 857, 840, 866.6, 860.9, 865.2, 828.8, 853.9, 866.4, 828.5, 853.4, 866.5, 840.1, 837.3, 862.5, 864.5, 862.3, 861.7 |
| Family B WA15 | 900.7, 892.8, 885.9, 892.7, 866.4, 881.3, 892.8, 890.9, 878.5, 865.9, 870.4, 888.3, 861.9, 891.1, 882, 868.8, 846.6, 877.1, 872.8, 872.6 |
| Family B WA16 | 268.1, 258.7, 247.6, 262, 252.9, 256.7, 267.5, 263.5, 265.2, 279.3, 270.2, 255.6, 243.1, 241.5, 267.9, 255.2, 249.3, 253.8, 242.5, 264.3 |
| Family B WA17 | 85.7, 128.9, 132.7, 136.7, 133.1, 84.3, 96.6, 69.3, 82.3, 67.9, 129, 120.3, 110.8, 76.8, 81.8, 89.8, 65.7, 119.2, 119.6, 75.1 |
| Family B WA18 | 828.1, 825.8, 863.9, 832.2, 869.8, 845, 841.8, 833.7, 866.9, 828, 842.9, 834.3, 845, 865.2, 839.9, 865.9, 824.8, 821.4, 845.3, 855.4 |
| Family B WA19 | 821.3, 856.6, 862.9, 839.7, 859.4, 867.3, 863.3, 866.6, 854.4, 835.9, 869.8, 866.2, 871.8, 867.6, 856.6, 857.1, 847.7, 864, 856.3, 864.1 |
| Family provider | 33.98, 29.68, 25.76, 30.21, 27.43, 29.4, 26.25, 36.13, 30.8, 96.51, 30.57, 33.48, 28.98, 32.06, 30.46, 33.69, 30.33, 33.34, 37.12, 32.85, 34.06, 33.63, 30.4, 32.6, 37.35, 33.65, 30.72, 33.88, 29.71, 29.16, 31.02, 32.6, 34.16, 30.12, 33.18, 32.8, 33.13, 32.78, 27.36, 30.94 |
| Single parent WA20 | 58.2, 60.8, 55.8, 45.5, 54.2, 61.1, 61.2, 46.3, 60, 57.9, 59.1, 60.6, 55.9, 42, 64, 52.6, 39.7, 60.1, 57.2, 52.6 |
| Single parent WA21 | 333.3, 328.5, 331.2, 310.6, 317, 307.3, 324.4, 312.8, 339.1, 315.7, 361.9, 320.8, 355.9, 321.2, 312.1, 318.3, 326.6, 325.4, 323.8, 328 |
| Single A WA15 | 344.7, 338.1, 347.5, 350.6, 339.8, 355.6, 348.8, 345.9, 350.7, 354.1, 341.9, 349.1, 351.7, 352.5, 339.4, 349.2, 349.2, 358.6, 344.1, 365.1 |
| Single A WA16 | 147.6, 142.1, 142.6, 151, 146.5, 155.1, 159.9, 150.2, 143.5, 164.9, 173.3, 165.8, 172.8, 180.2, 165.2, 148.1, 141.5, 147.3, 148.7, 142 |
| Single A WA17 | 98, 84.5, 90.9, 81.4, 78.5, 74.9, 90.9, 83.6, 78, 83, 88.1, 88.4, 81.2, 94.7, 89.6, 90.4, 95.2, 79.6, 84.7, 86.5 |
| Single A WA18 | 870.1, 331.7, 328.9, 342.4, 857.4, 874.3, 861.3, 865.7, 847.4, 864.8, 847.1, 855.6, 329, 853.3, 872.4, 860.3, 857.3, 344.4, 326.9, 871.5 |
| Single A WA19 | 872, 863.1, 861.9, 853.8, 868.5, 870.8, 865.8, 863, 861.4, 869.9, 878.8, 874.9, 862.5, 869.2, 875.7, 860.3, 876.3, 861.9, 862, 859.9 |
| Single provider | 30.55, 30.64, 26.66, 30.77, 30.57, 27.3, 30.67, 30.54, 27.45, 30.48, 30.01, 30.62, 30.55, 30.6, 30.56, 30.7, 29.11, 30.67, 30.68, 30.58 |

</details>

## Epic 8 final candidate

This repeat used the same household after the assignment checks, request handler types and grayscale crop threshold had passed the extended regression suite. All 2,005 web build inputs were unchanged. Production web build `5yMdR9HkdJDK3ugOwVTMZ`. No measured errors or timeouts. All 20 single and 40 concurrent learner submissions survived replay exactly once. No update appeared under the wrong child.

| Operation | Single | Family, child A | Family, child B | Family, parent | Limit |
|---|---:|---:|---:|---:|---:|
| WA15 Open Today | 377.6 | 908.2 | 907 | — | 3000 |
| WA16 Resume a loaded lesson | 176.1 | 278.8 | 281.5 | — | 1000 |
| WA17 Show feedback | 105.6 | 123 | 142.3 | — | 1000 |
| WA18 Show explanation | 867.9 | 863.4 | 857.9 | — | 5000 |
| WA19 Confirm a draft | 882.9 | 881.3 | 877.8 | — | 2000 |
| WA20 Show import status | 67.5 | — | — | 802.1 | 2000 |
| WA21 Open family overview | 343.7 | — | — | 664.8 | 3000 |

Single-user responder · 20 requests. 95th percentile 35.67 ms.

Family responder · 40 requests. 95th percentile 42.05 ms.

<details>
<summary>Trial times in run order (ms)</summary>

| Operation | All measured times |
|---|---|
| Family parent WA20 | 63.4, 119.5, 112.7, 49.5, 73, 50.4, 110, 198.9, 107.6, 52.3, 799.7, 816, 104.3, 802.1, 301.5, 112.8, 93.2, 59, 109.4, 48.4 |
| Family parent WA21 | 615.5, 664.1, 664.8, 611.9, 632.7, 609.5, 627.8, 647.7, 618, 587.3, 645.6, 631.5, 643, 641.6, 669.9, 655.7, 636.5, 614.7, 622.4, 633.6 |
| Family A WA15 | 908.2, 899.4, 873.6, 895.4, 876.8, 894.2, 881.3, 905, 893.3, 909.6, 872.3, 872.2, 900.8, 894.7, 889.9, 879.8, 896.3, 898.2, 890.5, 893.4 |
| Family A WA16 | 264.6, 261.8, 271, 265.1, 183.9, 258.1, 245.2, 267.9, 272.4, 260.9, 257.9, 278.8, 275.7, 260.9, 275.8, 263.6, 293.6, 265.1, 270.5, 277.8 |
| Family A WA17 | 76.5, 77, 100.5, 114.5, 124.3, 103, 79.7, 83.9, 95.2, 106.1, 123, 91.4, 121.9, 85.6, 87.2, 104.2, 120.4, 88.3, 109.7, 83.3 |
| Family A WA18 | 855.4, 839.4, 844, 822.2, 854.3, 863.4, 856.7, 837.5, 823.6, 846, 845.1, 860.6, 838.3, 825, 843.3, 837.5, 848.2, 838.6, 824.5, 865.3 |
| Family A WA19 | 871, 863.4, 871.5, 879.8, 882.8, 865.5, 881.3, 838.6, 841.8, 863, 853.5, 863.9, 868.1, 865, 868.8, 853.1, 849.3, 862.3, 866.8, 837.4 |
| Family B WA15 | 907, 898.2, 878.8, 895.8, 867.7, 893.5, 891.6, 903.8, 892.1, 908.9, 871.5, 876.1, 899.6, 893.4, 889, 878.7, 895.1, 897.5, 891.1, 891.9 |
| Family B WA16 | 265.9, 253.8, 261.1, 264.3, 241.7, 271, 236.4, 267.2, 272.6, 281.5, 257.8, 271.1, 277, 281.7, 270.8, 266.7, 275.4, 266.1, 266.2, 259.3 |
| Family B WA17 | 148.7, 121.1, 71.3, 97.7, 85.9, 94.9, 94.1, 89.9, 64.5, 89.7, 95.6, 142.3, 91, 122.3, 133.7, 87.5, 133.4, 65.4, 89.5, 86.5 |
| Family B WA18 | 854.5, 857.3, 833.4, 831.8, 831.5, 841.5, 857.9, 833.6, 835.4, 847.7, 856.8, 866.5, 847.4, 833.5, 853.9, 842, 840.1, 834.7, 852.2, 851.6 |
| Family B WA19 | 860.1, 867.7, 832.7, 877.8, 886.8, 869.8, 863, 872.6, 865.1, 866, 864.7, 847.2, 839.6, 840.5, 855.9, 865.3, 866.7, 843.3, 868.2, 863.6 |
| Family provider | 35.48, 37.59, 30.76, 31.25, 38.34, 37.62, 38.38, 38.02, 32.85, 33.46, 32.54, 35.22, 35.36, 38.4, 26.52, 42.05, 35.96, 38.11, 32.12, 34.18, 30.56, 31.71, 35.6, 37.74, 35.39, 38.34, 26.89, 30.94, 30.06, 32.66, 34.29, 36.11, 28.76, 35.22, 37.39, 44.57, 30.86, 101.55, 32.17, 35.33 |
| Single parent WA20 | 45.5, 61.4, 58.8, 61.5, 46.4, 52, 50.9, 64.1, 49.8, 73.7, 49.7, 52.6, 54.6, 64.2, 48.5, 67.4, 67.5, 53.3, 61.7, 39.5 |
| Single parent WA21 | 349.8, 337.3, 308.7, 331.6, 326.7, 334.6, 329.4, 337.5, 325.9, 317.9, 343.7, 330.6, 324.6, 326.4, 322.1, 327.7, 320.5, 329.3, 322.9, 317.6 |
| Single A WA15 | 372.4, 356.1, 353.1, 367.5, 381.2, 357.3, 363.9, 338.6, 351.2, 355.8, 377.6, 344.1, 334.3, 336.7, 352.2, 351, 363.7, 346.7, 338.6, 347.8 |
| Single A WA16 | 167.6, 143.3, 178.2, 172.2, 165.6, 156.8, 155.4, 146.6, 165.3, 170.7, 164.4, 149.7, 170.7, 168.5, 162.5, 176.1, 155.9, 149.2, 161.1, 172.3 |
| Single A WA17 | 94.8, 66.5, 96.4, 100.5, 101.8, 97.3, 112.2, 79.7, 76.1, 105.2, 99.1, 93.6, 100.2, 93.9, 87.1, 94.9, 99.1, 104.6, 105.6, 97.1 |
| Single A WA18 | 857.7, 862, 328.9, 856.7, 867.9, 861.7, 862.2, 335, 327.9, 329.2, 889.6, 350.1, 864.8, 863.9, 856.6, 340, 339, 860.8, 861.9, 327.9 |
| Single A WA19 | 862, 867.9, 857.9, 875.1, 870.4, 877.8, 885.5, 867.2, 872.7, 873.3, 871.3, 869.1, 877.2, 873.8, 882.9, 863.6, 872.7, 875, 881.6, 857.9 |
| Single provider | 34.2, 35.64, 35.58, 31.07, 36.97, 34.15, 34.91, 35.62, 35.61, 35.62, 35.57, 35.12, 30.1, 30.37, 35.61, 35.67, 35.64, 32.47, 35.56, 35.65 |

</details>
