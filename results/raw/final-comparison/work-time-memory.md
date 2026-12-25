# Counted work, time and memory

B is `fc90becff`, T is `a30589dd9` (`cbd1deb0a`), ET is `3b4194e56`. Each cell gives B / T / ET, or one value where all three are equal. "Found by" says which builds report the `void`. Where none does, a limit ended the search.

| Workload | Found by | Different types expanded | Expansions with repeats | Types visited (queue entries) | Repeated visits | Traversed edges | Types the compiler created |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 300 ordinary classes | all 300 by each | 601 | 900 | 2,400 | 1,797 | 2,400 | 2,408 |
| 1 member of an endless type | none | 50 | 50 | 51 | 0 | 51 | 137 |
| 1,000 members of endless types | none | 50 | 50 | 1,050 / 51 / 51 | 0 | 1,050 / 51 / 51 | 4,136 / 140 / 140 |
| 1 member, 10,000 arrays | B, T, ET | 1 | 1 | 20,001 | 0 | 20,001 | 41,145 |
| 1 member, 1,000 types side by side | ET | 51 / 51 / 1,001 | 51 / 51 / 1,001 | 1,051 / 1,051 / 2,001 | 0 | 1,051 / 1,051 / 2,001 | 4,168 |
| 1 member, 10,000 types side by side | none | 51 / 51 / 5,000 | 51 / 51 / 5,000 | 10,051 / 10,051 / 15,000 | 0 | 10,051 / 10,051 / 15,000 | 41,168 |
| 1 member, 1,000 types with 100 properties each | none | 101 / 101 / 5,000 | 101 / 101 / 5,000 | 6,052 / 6,052 / 101,141 | 0 | 6,101 / 6,101 / 108,999 | 10,284 / 10,284 / 105,284 |
| 20 members, 50 types with 100 properties each | none | 120 / 101 / 5,000 | 120 / 101 / 5,000 | 6,071 / 5,102 / 5,201 | 0 | 6,120 / 5,151 / 14,949 | 8,375 / 5,430 / 5,430 |
| 1 member, chain of 40 declarations, 2 branches | none | 1,898 / 1,898 / 5,000 | 1,898 / 1,898 / 5,000 | 3,565 / 3,565 / 10,001 | 0 | 3,614 / 3,614 / 10,001 | 7,805 / 7,805 / 20,329 |
| 1 member, chain of 40 declarations, 26 branches | none | 2,017 / 2,017 / 5,000 | 2,017 / 2,017 / 5,000 | 48,896 / 48,896 / 130,001 | 0 | 48,945 / 48,945 / 130,001 | 106,981 / 106,981 / 260,977 |
| 1 member, chain of 110 declarations, 26 branches | none | 5,587 / 5,000 / 5,000 | 5,587 / 5,000 / 5,000 | 139,966 / 130,001 / 130,001 | 0 | 140,015 / 130,001 / 130,001 | 305,781 / 284,497 / 260,977 |
| 1 member on 300 declarations | B | 18,943 / 5,000 / 5,000 | 18,943 / 5,000 / 5,000 | 18,946 / 5,032 / 5,032 | 0 | 18,977 / 5,032 / 5,032 | 23,490 / 12,542 / 12,542 |
| 100 members on 100 declarations | none | 9,802 / 5,000 / 5,000 | 9,803 / 5,000 / 5,000 | 10,109 / 5,032 / 5,032 | 4 / 0 / 0 | 10,157 / 5,032 / 5,032 | 12,346 / 7,690 / 7,690 |
| 1,000 members sharing one type | B, T, ET | 4,223 | 4,223,000 | 4,226,000 | 4,221,774 | 4,257,000 | 5,320 |

Counts come from copies of the builds with counters, whose reports are the same. For types without end, missing the report is the intended price of stopping.

## Time

Median milliseconds of linting one file, with the range. All builds take turns in one process. Node 25.9.0, TypeScript 6.0.3, load average 3 to 4 on this computer.

| Workload | Rounds | B | T | ET |
| --- | ---: | ---: | ---: | ---: |
| 300 ordinary classes | 7 | 115.6 (111.0 to 120.2) | 117.2 (113.4 to 125.3) | 117.1 (112.6 to 127.1) |
| 1 member of an endless type | 7 | 2.6 (2.5 to 2.8) | 2.7 (2.5 to 2.9) | 2.6 (2.5 to 2.8) |
| 1,000 members of endless types | 7 | 115.3 (109.1 to 128.5) | 24.8 (23.4 to 25.7) | 25.2 (23.8 to 25.9) |
| 1 member, 10,000 arrays | 7 | 91.1 (86.2 to 97.1) | 91.1 (84.1 to 99.2) | 92.5 (87.9 to 118.9) |
| 1 member, 1,000 types side by side | 7 | 13.2 (12.5 to 15.4) | 13.2 (12.5 to 18.4) | 17.6 (17.2 to 20.7) |
| 1 member, 10,000 types side by side | 7 | 110.3 (103.9 to 144.7) | 110.3 (103.2 to 111.4) | 134.9 (130.3 to 157.5) |
| 1 member, 1,000 types with 100 properties each | 7 | 31.7 (25.6 to 39.6) | 27.9 (26.2 to 36.1) | 359.7 (348.6 to 368.8) |
| 20 members, 50 types with 100 properties each | 7 | 29.5 (27.0 to 30.6) | 21.6 (19.2 to 22.1) | 35.1 (32.9 to 37.4) |
| 1 member, chain of 40 declarations, 2 branches | 7 | 34.6 (31.7 to 39.1) | 34.1 (32.8 to 42.5) | 54.8 (51.8 to 58.7) |
| 1 member, chain of 40 declarations, 26 branches | 7 | 362.0 (353.0 to 369.3) | 361.8 (351.5 to 365.2) | 626.7 (621.0 to 631.6) |
| 1 member, chain of 110 declarations, 26 branches | 5 | 920.6 (850.6 to 949.8) | 827.0 (797.1 to 955.7) | 586.9 (571.2 to 648.1) |
| 1 member on 300 declarations | 7 | 150.8 (138.0 to 167.4) | 73.9 (71.4 to 80.0) | 74.4 (72.3 to 78.3) |
| 100 members on 100 declarations | 7 | 87.7 (84.8 to 95.7) | 56.9 (55.4 to 71.3) | 58.5 (55.4 to 64.6) |
| 1,000 members sharing one type | 3 | 4,581.3 (4,579.9 to 4,865.1) | 4,802.9 (4,655.3 to 5,301.6) | 4,999.6 (4,750.4 to 5,295.4) |

## Peak memory

Growth of the JavaScript heap at its peak in MB, a new process for each lint, median of 3 runs (1 for the shared type). The second value has a young generation of 512 MB, so that less is collected on the way.

| Workload | B | T | ET |
| --- | ---: | ---: | ---: |
| 300 ordinary classes | 56 / 56 | 56 / 56 | 56 / 56 |
| 1 member, 10,000 types side by side | 74 / 74 | 74 / 74 | 74 / 74 |
| 1 member, 1,000 types with 100 properties each | 21 / 21 | 21 / 21 | 141 / 168 |
| 1 member, chain of 40 declarations, 26 branches | 99 / 104 | 99 / 104 | 181 / 194 |
| 1 member, chain of 110 declarations, 26 branches | 228 / 285 | 201 / 249 | 186 / 218 |
| 100 members on 100 declarations | 43 / 43 | 26 / 26 | 27 / 26 |
| 1,000 members sharing one type | 93 | 92 | 92 |
