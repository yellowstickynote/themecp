# Topic roadmap to ACPC 2027

26 units towards the Africa & Arab Collegiate Programming Championship (ACPC), one at a time. The order follows what came up at ACPC, at the Tunisian contest (TCPC) and at other national contests.

To track it in ThemeCP, run `cp roadmap.acpc-2027.json roadmap.json` and open the Roadmap page.

**The order works for a TCPC in March and in summer.** The first nine units are what decides places at TCPC and also serve ACPC. If TCPC is in summer, nothing is lost. If you move faster than the dates, keep going.

## How to do a unit

1. **Skip test:** try two core problems you haven't solved. Both solved without hints? Do the variations you don't recognise, then move on early.
2. **Read every starred document (★),** USACO Guide first. The others (☆) are for when something stays unclear: CP-Algorithms has exact code and proofs, YouKn0wWho has more problems.
3. **Work through the core variations.** Each one is a different way the topic shows up. After 60-75 minutes without progress, read the solution, then code it without looking.
4. **Say the sign out loud:** what in the statement should have told you? That's what contests test.
5. **Put your tested code in the team notebook.**

A unit is done when its **core** variations (★) are solved. If it isn't done on time, move on and use the catch-up weeks. Optional ones (☆) are for topics you enjoy or still feel unsure about.

**Return problems** come back about three and eight weeks after a unit, [listed by date](#return-problems) without their topic. Solve them before starting the day's unit work.

In ThemeCP, play one or two rounds a week with the matching topic, and leave the others without a topic.

**How much is it?** 173 core problems and 52 return problems: about 5 a week. Many are short.

## Calendar

| Dates 2027 | Unit | ★ Core | ☆ Optional |
|---|---|---|---|
| 4 Jan - 10 Jan | **1.** Binary search on the answer | 6 | 2 |
| 11 Jan - 17 Jan | **2.** Prefix sums, two pointers, meet in the middle | 5 | 1 |
| 18 Jan - 24 Jan | **3.** Bits and XOR | 6 | 1 |
| 25 Jan - 31 Jan | **4.** Primes, divisors, gcd, totient | 6 | 2 |
| 1 Feb - 7 Feb | **5.** Tree basics | 5 | 2 |
| 8 Feb - 14 Feb | **6.** Disjoint sets (DSU) | 6 | 2 |
| 15 Feb - 28 Feb | **7.** Tree DP and rerooting | 7 | 4 |
| 1 Mar - 14 Mar | **8.** Fenwick tree and offline queries | 8 | 2 |
| 15 Mar - 28 Mar | **9.** Segment tree and lazy propagation | 8 | 2 |
| 29 Mar - 4 Apr | *Catch up, one problem per unit from memory. TCPC if it's in March* | | |
| 5 Apr - 18 Apr | **10.** LCA, binary lifting, Euler tour | 8 | 3 |
| 19 Apr - 25 Apr | **11.** Graph search | 7 | 1 |
| 26 Apr - 2 May | **12.** Shortest paths and spanning trees | 6 | 3 |
| 3 May - 16 May | **13.** Bridges, components, 2-SAT | 8 | 3 |
| 17 May - 23 May | *Catch up, one problem per unit from memory* | | |
| 24 May - 6 Jun | **14.** Greedy with proof | 8 | 2 |
| 7 Jun - 13 Jun | **15.** Constructive and interactive | 6 | 2 |
| 14 Jun - 11 Jul | *TCPC if it's in summer: team contests and notebook. Otherwise move everything below forward* | | |
| 12 Jul - 18 Jul | **16.** Combinations and contributions | 6 | 2 |
| 19 Jul - 1 Aug | **17.** Inclusion-exclusion, Catalan, derangements | 8 | 2 |
| 2 Aug - 15 Aug | **18.** Probability and expected value | 8 | 2 |
| 16 Aug - 29 Aug | **19.** Knapsack, LIS and linear DP | 8 | 2 |
| 30 Aug - 12 Sep | **20.** Bitmask DP and digit DP | 8 | 2 |
| 13 Sep - 26 Sep | **21.** String matching | 9 | 1 |
| 27 Sep - 3 Oct | **22.** Trie and Aho-Corasick | 5 | 1 |
| 4 Oct - 17 Oct | **23.** Matching, flows, assignment | 6 | 3 |
| 18 Oct - 24 Oct | **24.** Matrix exponentiation | 5 | 0 |
| 25 Oct - 31 Oct | **25.** Games: Nim and Grundy numbers | 5 | 1 |
| 1 Nov - 7 Nov | **26.** Geometry basics and convex hull | 5 | 1 |
| From then | *The last mocks, repairs, short practice. No new topics* | | |

## If time runs short

Do only the core variations, and skip the two-week units' second week. Keep blocks A to D. From B, keep Fenwick trees, segment trees and LCA. **Never drop block C:** graphs are 17% of ACPC problems and only 4% of national ones, so nothing else will teach you them. Cut G first, since teammates can cover it.

**Left out on purpose:** suffix structures, centroid and heavy-light decomposition, persistent structures, FFT, DP optimisation. They appear mostly in problems that hardly any qualifying team solves.

## A. First: what decides places at TCPC

### 1. Binary search on the answer

*4 Jan - 10 Jan.* In all four TCPC editions, and it would have solved ACPC 2026 A.

- **USACO Guide:** ★ [Binary Search](https://usaco.guide/silver/binary-search), ★ [Optimizing Unimodal Functions](https://usaco.guide/gold/ternary-search)
- **YouKn0wWho:** ☆ [Binary Search](https://youkn0wwho.academy/topic-list/binary_search), ☆ [Ternary Search](https://youkn0wwho.academy/topic-list/ternary_search)
- **CP-Algorithms:** ☆ [ternary-search](https://cp-algorithms.com/num_methods/ternary_search.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Smallest maximum, largest minimum** | "Make the largest part as small as possible"; a greedy pass checks one guess | [Array Division](https://cses.fi/problemset/task/1085) |
| ★ **The check needs its own idea** | "What is the least time or cost?" is hard, "is x enough?" is easier | [Magic Ship](https://codeforces.com/problemset/problem/1117/C) (1900) |
| ★ **k-th value without listing them** | Far too many values; count how many are at most x | [Multiplication Table](https://cses.fi/problemset/task/2422) |
| ★ **Medians: turn values into +1 and -1** | "Median at least x" becomes "sum at least 0" | [Max Median](https://codeforces.com/problemset/problem/1486/D) (2100) |
| ★ **Take the best k, with k huge** | Gains shrink steadily; search for the last gain you take | [Bomb](https://codeforces.com/problemset/problem/1996/F) (1900) |
| ★ **One valley: ternary search** | The cost falls, then rises | [Devu and his Brother](https://codeforces.com/problemset/problem/439/D) (1700) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Averages: subtract the guess** | "Average at least x"; works with a DP as the check | [Average and Median](https://atcoder.jp/contests/abc236/tasks/abc236_e) (medium) |
| ☆ **Ternary search over real numbers** | The value is the worst case of two opposite goals | [Weakness and Poorness](https://codeforces.com/problemset/problem/578/C) (2000) |

### 2. Prefix sums, two pointers, meet in the middle

*11 Jan - 17 Jan.* TCPC 2024 G, H and I, which separated the teams.

- **USACO Guide:** ★ [Introduction to Prefix Sums](https://usaco.guide/silver/prefix-sums), ★ [Two Pointers](https://usaco.guide/silver/two-pointers), ★ [Sliding Window](https://usaco.guide/gold/sliding-window), ★ [Meet In The Middle](https://usaco.guide/gold/meet-in-the-middle)
- **YouKn0wWho:** ☆ [Two Pointers](https://youkn0wwho.academy/topic-list/two_pointers), ☆ [Meet in the Middle](https://youkn0wwho.academy/topic-list/meet_in_the_middle)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Equal prefixes** | Count subarrays whose sum is 0, k or divisible by m: a map of prefix values | [Subarray Divisibility](https://cses.fi/problemset/task/1662) |
| ★ **Window that only moves right** | "At most k different values"; a longer window only gets worse | [Distinct Values Subarrays II](https://cses.fi/problemset/task/2428) |
| ★ **Two pointers over sorted values** | Cover every requirement with the smallest spread | [Quiz Master](https://codeforces.com/problemset/problem/1777/C) (1700) |
| ★ **Difference array** | Many range updates, values read only at the end | [At Least One](https://atcoder.jp/contests/abc260/tasks/abc260_e) (medium) |
| ★ **Meet in the middle** | n is about 30 to 40: too big for 2^n, fine for 2^(n/2) | [Maximum Subsequence](https://codeforces.com/problemset/problem/888/E) (1800) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Sort one side, search in it** | "Choose four values with sum x" | [Sum of Four Values](https://cses.fi/problemset/task/1642) |

### 3. Bits and XOR

*18 Jan - 24 Jan.* In three of the four TCPC editions, and ACPC 2025 F.

- **USACO Guide:** ★ [Intro to Bitwise Operators](https://usaco.guide/silver/intro-bitwise), ★ [XOR Basis](https://usaco.guide/adv/xor-basis)
- **YouKn0wWho:** ☆ [Bit Manipulation](https://youkn0wwho.academy/topic-list/bit_manipulation), ☆ [The XOR Trick](https://youkn0wwho.academy/topic-list/the_xor_trick), ☆ [Vector Space and XOR Basis](https://youkn0wwho.academy/topic-list/basis_vector)
- **CP-Algorithms:** ☆ [bit-manipulation](https://cp-algorithms.com/algebra/bit-manipulation.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **One bit at a time** | A sum over pairs or subarrays of XOR, AND or OR | [Sum of XOR Functions](https://codeforces.com/problemset/problem/1879/D) (1700) |
| ★ **Prefix XOR** | XOR of a range; a repeated prefix means XOR 0 | [Vampiric Powers, anyone?](https://codeforces.com/problemset/problem/1847/C) (1400) |
| ★ **a + b = (a xor b) + 2 (a and b)** | Sum and XOR are both given | [Ehab the Xorcist](https://codeforces.com/problemset/problem/1325/D) (1700) |
| ★ **Moving bits between numbers** | An operation keeps the number of ones per bit: push them together | [AND, OR and square sum](https://codeforces.com/problemset/problem/1368/D) (1700) |
| ★ **Greedy from the top bit** | Maximise an XOR, or the number of ones under a limit | [Bits](https://codeforces.com/problemset/problem/484/A) (1700) |
| ★ **XOR basis** | "Which values can a subset reach?" | [Spices](https://atcoder.jp/contests/abc236/tasks/abc236_f) (hard) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Parity vectors of primes** | "The product is a square" | [Square Subsets](https://codeforces.com/problemset/problem/895/C) (2000) |

### 4. Primes, divisors, gcd, totient

*25 Jan - 31 Jan.* Every year at ACPC, three of four TCPC editions.

- **USACO Guide:** ★ [Divisibility](https://usaco.guide/gold/divisibility)
- **YouKn0wWho:** ☆ [Sieve, Prime Factorization and Divisors](https://youkn0wwho.academy/topic-list/sieve), ☆ [Number of Divisors / Sum of Divisors / Sigma Function](https://youkn0wwho.academy/topic-list/sigma_function), ☆ [Euler's Totient Function / Phi Function](https://youkn0wwho.academy/topic-list/eulers_totient_function)
- **CP-Algorithms:** ☆ [sieve-of-eratosthenes](https://cp-algorithms.com/algebra/sieve-of-eratosthenes.html), ☆ [phi-function](https://cp-algorithms.com/algebra/phi-function.html), ☆ [extended-euclid](https://cp-algorithms.com/algebra/extended-euclid-algorithm.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Sieve of smallest prime factors** | Factorise very many numbers up to about 10^7 | [Soldier and Number Game](https://codeforces.com/problemset/problem/546/D) (1700) |
| ★ **Loop over multiples** | "For every divisor"; costs only n log n in total | [Common Divisors](https://cses.fi/problemset/task/1081) |
| ★ **Each prime on its own** | gcd takes the minimum exponent, lcm the maximum | [Orac and LCM](https://codeforces.com/problemset/problem/1349/A) (1600) |
| ★ **Adding the same x to everything** | gcd of differences doesn't change | [Row GCD](https://codeforces.com/problemset/problem/1458/A) (1600) |
| ★ **Normal form** | "The product is a perfect k-th power": reduce exponents modulo k | [Power Products](https://codeforces.com/problemset/problem/1225/D) (1800) |
| ★ **Counting coprime numbers** | gcd(a + x, m) stays the same | [Same GCDs](https://codeforces.com/problemset/problem/1295/D) (1800) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Both gcd and lcm in one equation** | Try all divisors, then count ways per prime | [The Number of Pairs](https://codeforces.com/problemset/problem/1499/D) (2100) |
| ☆ **Linear congruence, extended Euclid** | "After how many steps is it at 0 modulo n?" | [Throne](https://atcoder.jp/contests/abc186/tasks/abc186_e) (medium) |

### 5. Tree basics

*1 Feb - 7 Feb.* Every harder tree technique builds on this.

- **USACO Guide:** ★ [Introduction to Tree Algorithms](https://usaco.guide/silver/intro-tree), ★ [Tree Diameter](https://usaco.guide/gold/tree-diameter)
- **YouKn0wWho:** ☆ [Tree Diameter](https://youkn0wwho.academy/topic-list/tree_diameter)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Subtree sizes and depths** | A value for every vertex from its children | [Subordinates](https://cses.fi/problemset/task/1674) |
| ★ **Diameter with two searches** | Longest path in a tree | [Tree Diameter](https://cses.fi/problemset/task/1131) |
| ★ **The farthest vertex is an end of the diameter** | "For every vertex, how far is the farthest one?" | [A Wide, Wide Graph](https://codeforces.com/problemset/problem/1805/D) (1800) |
| ★ **Each edge counts s * (n - s) times** | A sum over all pairs of vertices | [Maximum Distributed Tree](https://codeforces.com/problemset/problem/1401/D) (1800) |
| ★ **Diameter plus one more vertex** | Choose three vertices to cover the most edges | [Three Paths on a Tree](https://codeforces.com/problemset/problem/1294/F) (2000) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Centroid** | Removing it leaves parts of at most n/2 | [Finding a Centroid](https://cses.fi/problemset/task/2079) |
| ☆ **Chasing on a tree** | Who wins depends on the diameter and the speeds | [Tree Tag](https://codeforces.com/problemset/problem/1404/B) (1900) |

### 6. Disjoint sets (DSU)

*8 Feb - 14 Feb.* In 75% of recent ACPC contests but only 15% of national ones: you won't meet it by accident.

- **USACO Guide:** ★ [Disjoint Set Union](https://usaco.guide/gold/dsu)
- **YouKn0wWho:** ☆ [DSU / Union Find](https://youkn0wwho.academy/topic-list/dsu)
- **CP-Algorithms:** ☆ [disjoint-set-union](https://cp-algorithms.com/data_structures/disjoint_set_union.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Components as edges arrive** | Only additions, and questions about component sizes | [Road Construction](https://cses.fi/problemset/task/1676) |
| ★ **Sort edges and queries together** | "Using only edges up to w" | [Path Queries](https://codeforces.com/problemset/problem/1213/G) (1800) |
| ★ **Deletions: go backwards** | Edges disappear and all queries are known in advance | [Blackout 2](https://atcoder.jp/contests/abc264/tasks/abc264_e) (medium) |
| ★ **Parity: friends and enemies** | Two sides, "same" or "opposite" statements | [Mahmoud and a Dictionary](https://codeforces.com/problemset/problem/766/D) (2000) |
| ★ **Weights: differences between elements** | "x is d more than y"; look for a contradiction | [People on a Line](https://atcoder.jp/contests/arc090/tasks/arc090_b) (medium) |
| ★ **Jump to the next useful position** | Each position stops mattering after a few changes | [Range Update Point Query](https://codeforces.com/problemset/problem/1791/F) (1500) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Small to large** | Merge sets and always move the smaller one | [Colored Ball](https://atcoder.jp/contests/abc329/tasks/abc329_f) (medium) |
| ☆ **Undo and dynamic connectivity** | Edges come and go, all known in advance | [Dynamic Connectivity](https://cses.fi/problemset/task/2133) |

### 7. Tree DP and rerooting

*15 Feb - 28 Feb.* TCPC 2026 M.

- **USACO Guide:** ★ [DP on Trees - Introduction](https://usaco.guide/gold/dp-trees), ★ [DP on Trees - Solving For All Roots](https://usaco.guide/gold/all-roots)
- **YouKn0wWho:** ☆ [DP on Trees and DAGs](https://youkn0wwho.academy/topic-list/dp_on_trees_and_dags), ☆ [Rerooting Technique](https://youkn0wwho.academy/topic-list/rerooting_technique)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Take the vertex or not** | A choice at a vertex limits its children | [Tree Matching](https://cses.fi/problemset/task/1130) |
| ★ **A few states per vertex** | Only the extreme values can be best | [Parsa's Humongous Tree](https://codeforces.com/problemset/problem/1528/A) (1600) |
| ★ **Best two children** | The best path bends at some vertex | [The Fair Nut and the Best Path](https://codeforces.com/problemset/problem/1083/A) (1800) |
| ★ **Count vertices by depth** | "Pairs at distance exactly k", with small k | [Distance in Tree](https://codeforces.com/problemset/problem/161/D) (1800) |
| ★ **Cut the tree into equal pieces** | The sum or XOR of a piece is known beforehand | [Bakry and Partitioning](https://codeforces.com/problemset/problem/1592/C) (1700) |
| ★ **Rerooting** | The same answer wanted for every root | [Tree Distances II](https://cses.fi/problemset/task/1133) |
| ★ **Rerooting without undo** | You can't divide out a child: prefix and suffix products | [Subtree](https://atcoder.jp/contests/dp/tasks/dp_v) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Tree knapsack** | "Exactly k vertices in the subtree"; n^2 in total | [Tree Patrolling](https://atcoder.jp/contests/abc207/tasks/abc207_f) (hard) |
| ☆ **Counting ways to cut** | Each piece must satisfy a condition | [Appleman and Tree](https://codeforces.com/problemset/problem/461/B) (2000) |
| ☆ **Each bit on a tree path** | Sum of XOR over all paths | [Mahmoud and a xor trip](https://codeforces.com/problemset/problem/766/E) (2100) |
| ☆ **Rerooting with sums** | The score changes simply when the root moves one edge | [Tree Painting](https://codeforces.com/problemset/problem/1187/E) (2100) |

## B. Range and tree structures

### 8. Fenwick tree and offline queries

*1 Mar - 14 Mar.* Offline queries came up in all four TCPC editions.

- **USACO Guide:** ★ [Point Update Range Sum](https://usaco.guide/gold/PURS), ★ [Range Queries with Sweep Line](https://usaco.guide/plat/range-sweep), ★ [Offline Deletion](https://usaco.guide/adv/offline-del)
- **YouKn0wWho:** ☆ [BIT / Fenwick Tree](https://youkn0wwho.academy/topic-list/bit), ☆ [Ordered Set](https://youkn0wwho.academy/topic-list/ordered_set), ☆ [Inversions](https://youkn0wwho.academy/topic-list/inversions), ☆ [Offline Queries](https://youkn0wwho.academy/topic-list/offline_queries), ☆ [Mo's Algorithm](https://youkn0wwho.academy/topic-list/mos_algorithm)
- **CP-Algorithms:** ☆ [fenwick](https://cp-algorithms.com/data_structures/fenwick.html), ☆ [sparse-table](https://cp-algorithms.com/data_structures/sparse-table.html), ☆ [sqrt-decomposition](https://cp-algorithms.com/data_structures/sqrt_decomposition.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Point update, range sum** | Plain use | [Dynamic Range Sum Queries](https://cses.fi/problemset/task/1648) |
| ★ **k-th smallest and rank** | Values come and go: ordered set, or Fenwick over values | [Salary Queries](https://cses.fi/problemset/task/1144) |
| ★ **Inversions** | How many swaps of neighbours; parity of a permutation | [Inversion Counting](https://codeforces.com/problemset/problem/911/D) (1800) |
| ★ **Pairs i < j with a condition on prefix sums** | "How many subarrays have a sum below t?" | [Petya and Array](https://codeforces.com/problemset/problem/1042/D) (1800) |
| ★ **Triples through the middle** | Count smaller ones on the left times on the right | [Enemy is weak](https://codeforces.com/problemset/problem/61/E) (1900) |
| ★ **Compare counts from both sides** | First compute a number per position, then count pairs | [Pashmak and Parmida's problem](https://codeforces.com/problemset/problem/459/D) (1800) |
| ★ **Sort queries by right end** | Distinct values in a range | [Distinct Values Queries](https://cses.fi/problemset/task/1734) |
| ★ **Closest equal pair** | Only neighbouring equal values matter | [Closest Equals](https://codeforces.com/problemset/problem/522/D) (2000) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Cheapest rearrangement** | Match the equal letters in order, then count inversions | [String Reversal](https://codeforces.com/problemset/problem/1430/E) (1900) |
| ☆ **Mo's algorithm** | Adding or removing one end is easy, merging isn't | [Little Elephant and Array](https://codeforces.com/problemset/problem/220/B) (1800) |

### 9. Segment tree and lazy propagation

*15 Mar - 28 Mar.* TCPC 2024 K and 2025 B; a base for what follows.

- **USACO Guide:** ★ [More Applications of Segment Tree](https://usaco.guide/plat/segtree-ext), ★ [Range Update Range Query](https://usaco.guide/plat/RURQ)
- **YouKn0wWho:** ☆ [Segment Tree (Point Update Range Query)](https://youkn0wwho.academy/topic-list/segment_tree), ☆ [Segment Tree with Lazy Propagation](https://youkn0wwho.academy/topic-list/segment_tree_with_lazy_propagation)
- **CP-Algorithms:** ☆ [segment-tree](https://cp-algorithms.com/data_structures/segment_tree.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Minimum with updates** | Plain use | [Dynamic Range Minimum Queries](https://cses.fi/problemset/task/1649) |
| ★ **Nodes with prefix, suffix and best** | Best subarray in a range, with updates | [Subarray Sum Queries](https://cses.fi/problemset/task/1190) |
| ★ **Your own merge** | Write down what two halves need to know about each other | [Sereja and Brackets](https://codeforces.com/problemset/problem/380/C) (2000) |
| ★ **Walk down the tree** | "First position with at least x" | [Hotel Queries](https://cses.fi/problemset/task/1143) |
| ★ **Lazy add and lazy set** | Range updates and range questions | [Range Updates and Sums](https://cses.fi/problemset/task/1735) |
| ★ **Updates that die out** | Square root or number of divisors: each value changes only a few times | [SUM and REPLACE](https://codeforces.com/problemset/problem/920/F) (2000) |
| ★ **One tree per bit** | Range XOR with range sum | [XOR on Segment](https://codeforces.com/problemset/problem/242/E) (2000) |
| ★ **Almost all divisible** | Find whether at most one element breaks the rule | [Bash and a Tough Math Puzzle](https://codeforces.com/problemset/problem/914/D) (1900) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Build an array from range rules** | Apply all rules, then check them | [Interesting Array](https://codeforces.com/problemset/problem/482/B) (1800) |
| ☆ **Two lazy operations that mix** | Multiply and add | [Range Affine Range Sum](https://atcoder.jp/contests/practice2/tasks/practice2_k) |

### 10. LCA, binary lifting, Euler tour

*5 Apr - 18 Apr.* TCPC 2025 D and 2026 L, and many hard ACPC tree problems.

- **USACO Guide:** ★ [Euler Tour Technique](https://usaco.guide/gold/tree-euler), ★ [LCA with Euler Tour](https://usaco.guide/gold/lca-euler), ★ [Binary Jumping](https://usaco.guide/plat/binary-jump)
- **YouKn0wWho:** ☆ [Binary Lifting and LCA](https://youkn0wwho.academy/topic-list/binary_lifting_and_lca), ☆ [Euler Tour Technique](https://youkn0wwho.academy/topic-list/euler_tour_technique)
- **CP-Algorithms:** ☆ [lca](https://cp-algorithms.com/graph/lca.html), ☆ [lca-binary-lifting](https://cp-algorithms.com/graph/lca_binary_lifting.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Jump k steps up** | Very many steps on a fixed "next" | [Company Queries I](https://cses.fi/problemset/task/1687) |
| ★ **Distance between two vertices** | depth(a) + depth(b) - 2 depth(lca) | [Distance Queries](https://cses.fi/problemset/task/1135) |
| ★ **Shared part of two paths** | Three vertices: combine the three distances | [Misha, Grisha and Underground](https://codeforces.com/problemset/problem/832/D) (1900) |
| ★ **Is a vertex on the path?** | Distances add up exactly | [Passable Paths (hard version)](https://codeforces.com/problemset/problem/1702/G2) (2000) |
| ★ **All of these near one root path** | Replace each vertex by its parent, then compare with the deepest | [Tree Queries](https://codeforces.com/problemset/problem/1328/E) (1900) |
| ★ **A subtree is an interval** | Update or sum a whole subtree | [Subtree Queries](https://cses.fi/problemset/task/1137) |
| ★ **Subtree with lazy colours** | Few colours fit in one 64-bit mask | [New Year Tree](https://codeforces.com/problemset/problem/620/E) (2100) |
| ★ **Add along paths, read once at the end** | +1 at both ends, -2 at the LCA | [Fools and Roads](https://codeforces.com/problemset/problem/191/C) (1900) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Largest edge on a path** | "The best spanning tree that contains this edge" | [Minimum spanning tree for each edge](https://codeforces.com/problemset/problem/609/E) (2100) |
| ☆ **Same depth inside a subtree** | Binary search in a list per depth | [Blood Cousins](https://codeforces.com/problemset/problem/208/E) (2100) |
| ☆ **Lifting on an array** | "Next useful position" followed many times | [Lynyrd Skynyrd](https://codeforces.com/problemset/problem/1142/B) (2000) |

## C. Graphs, the gap between national contests and ACPC

### 11. Graph search

*19 Apr - 25 Apr.* Among the most common ACPC topics.

- **USACO Guide:** ★ [Shortest Paths with Unweighted Edges](https://usaco.guide/gold/unweighted-shortest-paths), ★ [Topological Sort](https://usaco.guide/gold/toposort), ★ [Introduction to Functional Graphs](https://usaco.guide/silver/func-graphs)
- **YouKn0wWho:** ☆ [0/1 BFS](https://youkn0wwho.academy/topic-list/0_1_bfs), ☆ [Topological Sorting](https://youkn0wwho.academy/topic-list/topological_sorting), ☆ [Cycle Detection](https://youkn0wwho.academy/topic-list/cycle_detection)
- **CP-Algorithms:** ☆ [01-bfs](https://cp-algorithms.com/graph/01_bfs.html), ☆ [topological-sort](https://cp-algorithms.com/graph/topological-sort.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Many starts at once** | "Distance to the nearest one of these" | [Nearest Opposite Parity](https://codeforces.com/problemset/problem/1272/E) (1900) |
| ★ **0-1 BFS** | Moves cost 0 or 1 | [Labyrinth](https://codeforces.com/problemset/problem/1063/B) (1800) |
| ★ **Extra state in the vertex** | A switch or a key changes what you can do: (vertex, state) | [Crystal Switches](https://atcoder.jp/contests/abc277/tasks/abc277_e) (easy) |
| ★ **DP in topological order** | Longest or best path without cycles | [Substring](https://codeforces.com/problemset/problem/919/D) (1700) |
| ★ **Direct edges along an order** | "Make it acyclic" | [Directing Edges](https://codeforces.com/problemset/problem/1385/E) (2000) |
| ★ **One cycle with trees on it** | n vertices and n edges | [Number of Simple Paths](https://codeforces.com/problemset/problem/1454/E) (2000) |
| ★ **Everyone has one next** | Functional graph: tails and cycles | [Planets Cycles](https://cses.fi/problemset/task/1751) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Two colours** | Odd cycles make it impossible; multiply over components | [Beautiful Graph](https://codeforces.com/problemset/problem/1093/D) (1700) |

### 12. Shortest paths and spanning trees

*26 Apr - 2 May.* Standard tools, quick to learn.

- **USACO Guide:** ★ [Shortest Paths with Non-Negative Edge Weights](https://usaco.guide/gold/shortest-paths), ★ [Minimum Spanning Trees](https://usaco.guide/gold/mst)
- **YouKn0wWho:** ☆ [Dijkstra's Algorithm](https://youkn0wwho.academy/topic-list/dijkstras_algorithm), ☆ [Floyd Warshall](https://youkn0wwho.academy/topic-list/floyd_warshall), ☆ [Minimum Spanning Tree (MST) - Prim's and Kruskal's](https://youkn0wwho.academy/topic-list/mst)
- **CP-Algorithms:** ☆ [dijkstra](https://cp-algorithms.com/graph/dijkstra.html), ☆ [mst-kruskal](https://cp-algorithms.com/graph/mst_kruskal.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Dijkstra with a coupon** | One special move, used at most once | [Flight Discount](https://cses.fi/problemset/task/1195) |
| ★ **Dijkstra with the thing you carry** | The cost of an edge depends on an earlier choice | [Bicycles](https://codeforces.com/problemset/problem/1915/G) (1800) |
| ★ **Floyd, adding vertices one by one** | Vertices are deleted: go backwards | [Greg and Graph](https://codeforces.com/problemset/problem/295/B) (1700) |
| ★ **One new edge** | Every distance improves only through it | [Roads in Berland](https://codeforces.com/problemset/problem/25/C) (1900) |
| ★ **Which edges are needed?** | An edge can go if another way is no longer | [Edge Deletion](https://atcoder.jp/contests/abc243/tasks/abc243_e) (medium) |
| ★ **Spanning tree with too many edges** | The edges come from a rule: take the cheap ones first | [GCD and MST](https://codeforces.com/problemset/problem/1513/D) (2000) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Spanning tree bit by bit** | Minimise an OR | [MinOr Tree](https://codeforces.com/problemset/problem/1624/G) (1900) |
| ☆ **Counting shortest paths** | Remove extra edges that aren't needed | [Jzzhu and Cities](https://codeforces.com/problemset/problem/449/B) (2000) |
| ☆ **Dijkstra over sets** | At most about 10 symptoms or switches | [Rudolf and CodeVid-23](https://codeforces.com/problemset/problem/1846/G) (1900) |

### 13. Bridges, components, 2-SAT

*3 May - 16 May.* ACPC 2026 I and H; ACPC keeps coming back to it.

- **USACO Guide:** ★ [BCCs and 2CCs](https://usaco.guide/adv/BCC-2CC), ★ [Strongly Connected Components](https://usaco.guide/adv/SCC)
- **YouKn0wWho:** ☆ [Articulation Bridges and Bridge Tree](https://youkn0wwho.academy/topic-list/articulation_bridges_and_bridge_tree), ☆ [Articulation Points and Block Cut Tree](https://youkn0wwho.academy/topic-list/articulation_points), ☆ [Strongly Connected Components (SCC)](https://youkn0wwho.academy/topic-list/scc), ☆ [2-SAT](https://youkn0wwho.academy/topic-list/2_sat)
- **CP-Algorithms:** ☆ [bridge-searching](https://cp-algorithms.com/graph/bridge-searching.html), ☆ [cutpoints](https://cp-algorithms.com/graph/cutpoints.html), ☆ [strongly-connected-components](https://cp-algorithms.com/graph/strongly-connected-components.html), ☆ [2-sat](https://cp-algorithms.com/graph/2SAT.html)
- **Also:** Solve ACPC 2026 I, once the core problems are done

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Bridges** | "Which road can't be lost?" | [Necessary Roads](https://cses.fi/problemset/task/2076) |
| ★ **Articulation points** | "Which city can't be lost?" | [Necessary Cities](https://cses.fi/problemset/task/2077) |
| ★ **Pairs separated by a bridge** | Subtree size times the rest | [Non-academic Problem](https://codeforces.com/problemset/problem/1986/F) (1900) |
| ★ **Bridge tree** | Shrink the parts without bridges, then it's a tree problem | [We Need More Bosses](https://codeforces.com/problemset/problem/1000/E) (2100) |
| ★ **Strongly connected components** | One choice per group that can reach each other | [Checkposts](https://codeforces.com/problemset/problem/427/C) (1700) |
| ★ **DP on the condensed graph** | Collect values while walking freely | [Coin Collector](https://cses.fi/problemset/task/1686) |
| ★ **Count sources and sinks** | "Fewest new edges so that everything is reachable" | [Reachability from the Capital](https://codeforces.com/problemset/problem/999/E) (2000) |
| ★ **2-SAT** | Two options each, with rules about pairs | [Giant Pizza](https://cses.fi/problemset/task/1684) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Direct all edges** | Possible without bridges | [Strongly Connected Edges](https://cses.fi/problemset/task/2177) |
| ☆ **Use every edge once** | Euler circuit: even degrees | [Mail Delivery](https://cses.fi/problemset/task/1691) |
| ☆ **Values that shrink inside a component** | Walk around until nothing is left | [Ralph and Mushrooms](https://codeforces.com/problemset/problem/894/E) (2100) |

## D. Ideas and proofs

### 14. Greedy with proof

*24 May - 6 Jun.* Write the proof or a brute force each time.

- **USACO Guide:** ★ [Greedy Algorithms with Sorting](https://usaco.guide/silver/greedy-sorting)
- **YouKn0wWho:** ☆ [Exchange Arguments](https://youkn0wwho.academy/topic-list/exchange_arguments)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Swap two neighbours** | The order matters: compare ab with ba | [The Smallest String Concatenation](https://codeforces.com/problemset/problem/632/C) (1700) |
| ★ **Fix the order, then DP** | After sorting by one key, only the choice is left | [Tower](https://atcoder.jp/contests/dp/tasks/dp_x) |
| ★ **Intervals with several helpers** | Earliest end first, latest free helper | [Movie Festival II](https://cses.fi/problemset/task/1632) |
| ★ **Order doesn't change the total** | Show which part is constant | [Tasks and Deadlines](https://cses.fi/problemset/task/1630) |
| ★ **Take it, regret it later** | Heap: throw out the worst choice so far | [Potions (Hard Version)](https://codeforces.com/problemset/problem/1526/C2) (1600) |
| ★ **Buy early, use late** | Heap with the same idea over time | [Money Buys Less Happiness Now ](https://codeforces.com/problemset/problem/1974/G) (2000) |
| ★ **Work outwards from the middle** | The condition compares with every prefix | [Least Prefix Sum](https://codeforces.com/problemset/problem/1779/C) (1600) |
| ★ **Win the cheapest first** | Then check one special opponent | [Yet Another Tournament](https://codeforces.com/problemset/problem/1783/C) (1700) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Split into gains and losses** | Gains by need, losses by what they leave | [Complete the Projects (easy version)](https://codeforces.com/problemset/problem/1203/F1) (2100) |
| ☆ **Two plans, take the better one** | Match weak with weak, or strong with strong | [Ciel and Duel](https://codeforces.com/problemset/problem/321/B) (1900) |

### 15. Constructive and interactive

*7 Jun - 13 Jun.* ACPC 2025 C was interactive.

- **USACO Guide:** ★ [Interactive and Communication Problems](https://usaco.guide/adv/interactive)
- **YouKn0wWho:** ☆ [Basic Constructive Algorithms](https://youkn0wwho.academy/topic-list/constructive_algorithms), ☆ [Invariants and Monovariants](https://youkn0wwho.academy/topic-list/invariants_and_monovariants), ☆ [Interactive Problems](https://youkn0wwho.academy/topic-list/interactive_problems)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Build a move that changes one thing** | Any target within 2n or 3n moves | [Prefix Flip (Hard Version)](https://codeforces.com/problemset/problem/1381/A2) (1700) |
| ★ **What never changes?** | Parity of inversions, or sums of some positions | [Swap Dilemma](https://codeforces.com/problemset/problem/1983/D) (1700) |
| ★ **Interactive binary search** | One bit of information per question | [Guessing the Greatest (easy version)](https://codeforces.com/problemset/problem/1486/C1) (1600) |
| ★ **Two questions, one sure value** | Compare both answers | [Chocolate Bunny](https://codeforces.com/problemset/problem/1407/C) (1600) |
| ★ **Rebuild a tree from distances** | Ask only from the smaller side | [Lost Tree](https://codeforces.com/problemset/problem/1534/D) (1800) |
| ★ **Use the answer to choose the next question** | Count ones after subtracting | [Bit Guessing Game](https://codeforces.com/problemset/problem/1780/D) (1800) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **AND and OR give the sum** | Three sums give three values | [Take a Guess](https://codeforces.com/problemset/problem/1556/D) (1800) |
| ☆ **Keep half the bits fixed** | Two questions of fixed size | [XOR Guessing](https://codeforces.com/problemset/problem/1207/E) (1900) |

## E. Counting

### 16. Combinations and contributions

*12 Jul - 18 Jul.* ACPC 2025 G; the base for all counting.

- **USACO Guide:** ★ [Modular Arithmetic](https://usaco.guide/gold/modular), ★ [Combinatorics](https://usaco.guide/gold/combo)
- **YouKn0wWho:** ☆ [Permutations, Combinations and Basic Counting Problems](https://youkn0wwho.academy/topic-list/permutations_and_combinations), ☆ [Stars and Bars](https://youkn0wwho.academy/topic-list/stars_and_bars), ☆ [Contribution Technique](https://youkn0wwho.academy/topic-list/contribution_technique)
- **CP-Algorithms:** ☆ [binomial-coefficients](https://cp-algorithms.com/combinatorics/binomial-coefficients.html), ☆ [stars-and-bars](https://cp-algorithms.com/combinatorics/stars_and_bars.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Binomials modulo a prime** | Factorials and inverse factorials | [Binomial Coefficients](https://cses.fi/problemset/task/1079) |
| ★ **Stars and bars** | Split n equal things among k people | [Distributing Apples](https://cses.fi/problemset/task/1716) |
| ★ **Contribution of each element** | Sum over all subarrays: in how many is it the maximum? | [Imbalanced Array](https://codeforces.com/problemset/problem/817/D) (1900) |
| ★ **Each prime's exponents separately** | Number of ways to write M as a product | [Factorization](https://atcoder.jp/contests/abc110/tasks/abc110_d) (medium) |
| ★ **Increasing sequences** | Same as choosing a multiset | [Array](https://codeforces.com/problemset/problem/57/C) (1900) |
| ★ **How many of each kind** | Fix the count, check it, then choose places | [Beautiful Numbers](https://codeforces.com/problemset/problem/300/C) (1800) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Count per level** | Every assignment is a random one | [Score of a Tree](https://codeforces.com/problemset/problem/1777/D) (1900) |
| ☆ **Paths through Pascal's triangle** | Sums along a row or diagonal | [Placing Jinas](https://codeforces.com/problemset/problem/1696/E) (2000) |

### 17. Inclusion-exclusion, Catalan, derangements

*19 Jul - 1 Aug.* Modular counting scares teams off, so it wins places.

- **USACO Guide:** ★ [Inclusion-Exclusion Principle](https://usaco.guide/plat/PIE), ★ [Catalan Numbers](https://usaco.guide/adv/catalan)
- **YouKn0wWho:** ☆ [Principle of Inclusion and Exclusion (PIE)](https://youkn0wwho.academy/topic-list/principle_of_inclusion_and_exclusion), ☆ [Catalan Numbers](https://youkn0wwho.academy/topic-list/catalan_numbers)
- **CP-Algorithms:** ☆ [inclusion-exclusion](https://cp-algorithms.com/combinatorics/inclusion-exclusion.html), ☆ [catalan-numbers](https://cp-algorithms.com/combinatorics/catalan-numbers.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Multiples of some primes** | Add single ones, subtract pairs | [Prime Multiples](https://cses.fi/problemset/task/2185) |
| ★ **Numbers sharing a factor** | Subsets of the primes of one number | [Count GCD](https://codeforces.com/problemset/problem/1750/D) (1800) |
| ★ **gcd exactly g** | From large g to small, subtract the multiples | [Coprime Subsequences](https://codeforces.com/problemset/problem/803/F) (2000) |
| ★ **Nobody gets their own** | Derangements | [Christmas Party](https://cses.fi/problemset/task/1717) |
| ★ **Grid paths around holes** | Subtract by the first hole you touch | [Grid 2](https://atcoder.jp/contests/dp/tasks/dp_y) |
| ★ **Never below zero** | Reflection; Catalan numbers | [White and Black Balls](https://atcoder.jp/contests/abc205/tasks/abc205_e) (hard) |
| ★ **Exactly k of n conditions** | Weights with binomials | [Loud Cicada](https://atcoder.jp/contests/abc423/tasks/abc423_f) (medium) |
| ★ **Count tree shapes** | DP over the size of the left part | [How many trees?](https://codeforces.com/problemset/problem/9/D) (1900) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Almost sorted permutations** | Choose who moves, then derange them | [Almost Identity Permutations](https://codeforces.com/problemset/problem/888/D) (1600) |
| ☆ **Equal up to rotation** | Burnside: average over the rotations | [Counting Necklaces](https://cses.fi/problemset/task/2209) |

### 18. Probability and expected value

*2 Aug - 15 Aug.* Nearly always linearity: one element or pair at a time.

- **YouKn0wWho:** ★ [Probabilities and Expected Values](https://youkn0wwho.academy/topic-list/probabilities_and_expected_values), ★ [Expected Value Powers Technique](https://youkn0wwho.academy/topic-list/expected_value_powers_technique)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **One indicator at a time** | "Expected number of pairs or events" | [Inversion Probability](https://cses.fi/problemset/task/1728) |
| ★ **Neighbours only** | Each event depends on two neighbours | [Wet Shark and Flowers](https://codeforces.com/problemset/problem/621/C) (1700) |
| ★ **Expected maximum** | Sum of P(max >= k) | [Candy Lottery](https://cses.fi/problemset/task/1727) |
| ★ **Waiting for the first success** | 1/p tries on average | [Journey](https://atcoder.jp/contests/abc194/tasks/abc194_d) (easy) |
| ★ **The state may not change** | Move E(state) to one side | [Sushi](https://atcoder.jp/contests/dp/tasks/dp_j) |
| ★ **DP over counts** | Who is left: (a, b) or (a, b, c) | [Bag of mice](https://codeforces.com/problemset/problem/148/D) (1800) |
| ★ **Squares and higher powers** | Keep E(L) and E(L^2) together | [Let's Play Osu!](https://codeforces.com/problemset/problem/235/B) (2000) |
| ★ **Sets of survivors** | At most 18 or so | [Fish](https://codeforces.com/problemset/problem/16/E) (1900) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **XOR states** | Values are small: DP over all of them | [Expected Power](https://codeforces.com/problemset/problem/2020/E) (2000) |
| ☆ **Capacity can go negative** | Shift the index; clip what doesn't matter | [Wizards and Huge Prize](https://codeforces.com/problemset/problem/167/B) (1800) |

## F. Dynamic programming and strings

### 19. Knapsack, LIS and linear DP

*16 Aug - 29 Aug.* ACPC 2025 M.

- **USACO Guide:** ★ [Knapsack DP](https://usaco.guide/gold/knapsack), ★ [Longest Increasing Subsequence](https://usaco.guide/gold/lis), ★ [Bitsets](https://usaco.guide/plat/bitsets)
- **YouKn0wWho:** ☆ [Knapsack and Basic Dynamic Programming](https://youkn0wwho.academy/topic-list/knapsack), ☆ [Knapsack and Subset Sum Optimizations](https://youkn0wwho.academy/topic-list/subset_sum_in_sqrt), ☆ [Longest Increasing Subsequence (LIS)](https://youkn0wwho.academy/topic-list/lis)
- **CP-Algorithms:** ☆ [knapsack](https://cp-algorithms.com/dynamic_programming/knapsack.html), ☆ [longest-increasing-subsequence](https://cp-algorithms.com/dynamic_programming/longest_increasing_subsequence.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Each item once** | Go through the capacity downwards | [Book Shop](https://cses.fi/problemset/task/1158) |
| ★ **Items again and again, order ignored** | Loop over items outside | [Coin Combinations II](https://cses.fi/problemset/task/1636) |
| ★ **Huge capacity, small values** | Swap the two: least weight per value | [Knapsack 2](https://atcoder.jp/contests/dp/tasks/dp_e) |
| ★ **Speed up with prefix sums** | Each state sums over a range | [Candies](https://atcoder.jp/contests/dp/tasks/dp_m) |
| ★ **LIS in n log n** | Longest chain in one order | [Increasing Subsequence](https://cses.fi/problemset/task/1145) |
| ★ **Sort, then knapsack** | Only the largest chosen item matters | [Colored Balls](https://codeforces.com/problemset/problem/1954/D) (1800) |
| ★ **Expand the square** | The total is fixed, so only one sum is free | [Yet Another Minimization Problem](https://codeforces.com/problemset/problem/1637/D) (1800) |
| ★ **Follow values, not positions** | dp[value] from dp[value - 1] | [Consecutive Subsequence](https://codeforces.com/problemset/problem/977/F) (1700) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Reachable pairs of sums** | Second dimension for the subset's sum | [The Values You Can Make](https://codeforces.com/problemset/problem/687/C) (1900) |
| ☆ **Zeros at the end** | Count twos for each number of fives | [Round Subset](https://codeforces.com/problemset/problem/837/D) (2100) |

### 20. Bitmask DP and digit DP

*30 Aug - 12 Sep.* ACPC 2026 N and F.

- **USACO Guide:** ★ [Bitmask DP](https://usaco.guide/gold/dp-bitmasks), ★ [Digit DP](https://usaco.guide/gold/digit-dp)
- **YouKn0wWho:** ☆ [Bitmask DP](https://youkn0wwho.academy/topic-list/bitmask_dp), ☆ [Digit DP](https://youkn0wwho.academy/topic-list/digit_dp)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Order of a small set** | dp[set][last] | [Kefa and Dishes](https://codeforces.com/problemset/problem/580/D) (1800) |
| ★ **Match people one by one** | The size of the set says whose turn it is | [Matching](https://atcoder.jp/contests/dp/tasks/dp_o) |
| ★ **Best pair as the value** | (rides, weight of the last one) | [Elevator Rides](https://cses.fi/problemset/task/1653) |
| ★ **Split into groups** | Subsets of subsets: 3^n | [Grouping](https://atcoder.jp/contests/dp/tasks/dp_u) |
| ★ **Always serve the first one left** | Removes useless orders | [Looking for Order](https://codeforces.com/problemset/problem/8/C) (2000) |
| ★ **Digits under a limit** | (position, still equal to the limit?, property) | [Digit Sum](https://atcoder.jp/contests/dp/tasks/dp_s) |
| ★ **No two equal neighbours** | Leading zeros need their own state | [Counting Numbers](https://cses.fi/problemset/task/2220) |
| ★ **Divisible by its own digit sum** | Fix the sum first | [Digit Sum Divisible](https://atcoder.jp/contests/abc336/tasks/abc336_e) (medium) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Few digits that matter** | List them all, then search | [Classy Numbers](https://codeforces.com/problemset/problem/1036/C) (1900) |
| ☆ **Sums over subsets** | "For every mask, all its submasks" | [SOS Bit Problem](https://cses.fi/problemset/task/1654) |

### 21. String matching

*13 Sep - 26 Sep.* ACPC 2025 A used KMP inside a DP.

- **USACO Guide:** ★ [Hashing](https://usaco.guide/gold/hashing), ★ [String Searching](https://usaco.guide/adv/string-search)
- **YouKn0wWho:** ☆ [String Hashing](https://youkn0wwho.academy/topic-list/string_hashing), ☆ [Knuth Morris Pratt (KMP) and Prefix Automaton](https://youkn0wwho.academy/topic-list/kmp), ☆ [Z Algorithm](https://youkn0wwho.academy/topic-list/z_algorithm)
- **CP-Algorithms:** ☆ [string-hashing](https://cp-algorithms.com/string/string-hashing.html), ☆ [prefix-function](https://cp-algorithms.com/string/prefix-function.html), ☆ [z-function](https://cp-algorithms.com/string/z-function.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Find a pattern** | KMP or Z, plain | [String Matching](https://cses.fi/problemset/task/1753) |
| ★ **Borders and periods** | Follow the prefix function back | [Finding Periods](https://cses.fi/problemset/task/1733) |
| ★ **Count every border** | How often does each prefix occur? | [Prefixes and Suffixes](https://codeforces.com/problemset/problem/432/D) (2000) |
| ★ **Match up to a constant** | Compare differences or ratios | [MUH and Cube Walls](https://codeforces.com/problemset/problem/471/D) (1800) |
| ★ **Prefix, suffix and somewhere inside** | Z or KMP, second longest border | [Password](https://codeforces.com/problemset/problem/126/B) (1700) |
| ★ **Overlapping copies must agree** | Check with borders, count free places | [Tavas and Malekas](https://codeforces.com/problemset/problem/535/D) (1900) |
| ★ **KMP states inside a DP** | "Strings that contain or avoid p" | [Required Substring](https://cses.fi/problemset/task/1112) |
| ★ **Hash big things** | Compare modulo large primes | [Product Equality](https://atcoder.jp/contests/abc339/tasks/abc339_f) (medium) |
| ★ **Longest palindrome** | Manacher, or hash with binary search | [Longest Palindrome](https://cses.fi/problemset/task/1111) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Palindrome at both ends** | Cut equal ends, then one palindrome | [Prefix-Suffix Palindrome (Hard version)](https://codeforces.com/problemset/problem/1326/D2) (1800) |

## G. Share with the team: skip what a teammate owns

### 22. Trie and Aho-Corasick

*27 Sep - 3 Oct.* ACPC 2024 H.

- **USACO Guide:** ★ [String Searching](https://usaco.guide/adv/string-search)
- **YouKn0wWho:** ★ [Trie on Strings and Bits](https://youkn0wwho.academy/topic-list/trie), ★ [Aho Corasick](https://youkn0wwho.academy/topic-list/aho_corasick)
- **CP-Algorithms:** ☆ [aho-corasick](https://cp-algorithms.com/string/aho_corasick.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Words inside a DP** | Walk the trie from each position | [Word Combinations](https://cses.fi/problemset/task/1731) |
| ★ **Largest XOR with a number** | Trie of bits, always try the opposite | [Vasiliy's Multiset](https://codeforces.com/problemset/problem/706/D) (1800) |
| ★ **Count XOR below a limit** | Walk along the limit, add whole branches | [Choosing The Commander](https://codeforces.com/problemset/problem/817/E) (2000) |
| ★ **Different substrings** | Insert every start, count the nodes | [Good Substrings](https://codeforces.com/problemset/problem/271/D) (1800) |
| ★ **Many patterns at once** | Aho-Corasick | [Finding Patterns](https://cses.fi/problemset/task/2102) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Subarrays with a large XOR** | Prefix XOR plus a trie | [Beautiful Subarrays](https://codeforces.com/problemset/problem/665/E) (2100) |

### 23. Matching, flows, assignment

*4 Oct - 17 Oct.* Bipartite matching is in half of ACPC contests and almost no national one.

- **USACO Guide:** ★ [Maximum Flow](https://usaco.guide/adv/max-flow), ★ [Minimum Cut](https://usaco.guide/adv/min-cut), ★ [Minimum Cost Flow](https://usaco.guide/adv/min-cost-flow)
- **YouKn0wWho:** ☆ [Bipartite Matching (HopCroft Karp Algorithm and Kuhn's Algorithm)](https://youkn0wwho.academy/topic-list/bipartite_matching), ☆ [Maximum Flow / Minimum Cut](https://youkn0wwho.academy/topic-list/max_flow), ☆ [Hungarian Algorithm / Bipartite Weighted Matching](https://youkn0wwho.academy/topic-list/hungarian_algorithm), ☆ [Min Cost Max Flow (MCMF)](https://youkn0wwho.academy/topic-list/min_cost_max_flow)
- **CP-Algorithms:** ☆ [kuhn-maximum-bipartite-matching](https://cp-algorithms.com/graph/kuhn_maximum_bipartite_matching.html), ☆ [dinic](https://cp-algorithms.com/graph/dinic.html), ☆ [hungarian-algorithm](https://cp-algorithms.com/graph/hungarian-algorithm.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Pairs from two sides** | Bipartite matching | [School Dance](https://cses.fi/problemset/task/1696) |
| ★ **Rows against columns** | Each cell joins one row and one column: fewest lines to cover all | [Coin Grid](https://cses.fi/problemset/task/1709) |
| ★ **Cheapest way to cut** | Minimum cut equals maximum flow | [Police Chase](https://cses.fi/problemset/task/1695) |
| ★ **Paths that share no edge** | Capacity 1 | [Distinct Routes](https://cses.fi/problemset/task/1711) |
| ★ **Assign each one task** | Hungarian, or flow with costs | [Task Assignment](https://cses.fi/problemset/task/2129) |
| ★ **Pairs (odd, even)** | The index parity gives two sides; one flow per prime | [Array and Operations](https://codeforces.com/problemset/problem/498/C) (2100) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Dominoes on a grid** | Colour it like a chessboard | [Tatami](https://atcoder.jp/contests/abc285/tasks/abc285_g) (hard) |
| ☆ **Pay for a tool, earn from projects** | Closure: minimum cut | [Unlock Achievement](https://atcoder.jp/contests/abc326/tasks/abc326_g) (hard) |
| ☆ **Letters with costs** | Small flow with costs | [Build String](https://codeforces.com/problemset/problem/237/E) (2000) |

### 24. Matrix exponentiation

*18 Oct - 24 Oct.* ACPC 2024 F.

- **USACO Guide:** ★ [Matrix Exponentiation](https://usaco.guide/plat/matrix-expo)
- **YouKn0wWho:** ☆ [Matrix Exponentiation](https://youkn0wwho.academy/topic-list/matrix_exponentiation)
- **CP-Algorithms:** ☆ [binary-exp](https://cp-algorithms.com/algebra/binary-exp.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Linear recurrence, huge n** | Each term from a few before it | [Throwing Dice](https://cses.fi/problemset/task/1096) |
| ★ **Paths with exactly k edges** | Power of the adjacency matrix | [Walk](https://atcoder.jp/contests/dp/tasks/dp_r) |
| ★ **Shortest path with k edges** | Same, with min and + | [Graph Paths II](https://cses.fi/problemset/task/1724) |
| ★ **Which pairs may be neighbours** | Build the matrix from the rule | [Xor-sequences](https://codeforces.com/problemset/problem/691/E) (1900) |
| ★ **Geometric sum without division** | The modulus isn't prime | [Geometric Progression](https://atcoder.jp/contests/abc293/tasks/abc293_e) (medium) |

### 25. Games: Nim and Grundy numbers

*25 Oct - 31 Oct.* Cheap to learn, short to code.

- **USACO Guide:** ★ [Game Theory](https://usaco.guide/adv/game-theory)
- **YouKn0wWho:** ☆ [Grundy Number and Basic Game Theory](https://youkn0wwho.academy/topic-list/grundy_number)
- **CP-Algorithms:** ☆ [sprague-grundy-nim](https://cp-algorithms.com/game_theory/sprague-grundy-nim.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Winning and losing positions** | Small game: compute them all | [Stick Game](https://cses.fi/problemset/task/1729) |
| ★ **Nim** | Independent heaps: XOR | [Nim Game I](https://cses.fi/problemset/task/1730) |
| ★ **At most k per move** | Heap size modulo k + 1 | [Nim Game II](https://cses.fi/problemset/task/1098) |
| ★ **Grundy numbers** | Heaps that split, or odd rules | [Grundy's Game](https://cses.fi/problemset/task/2207) |
| ★ **Find the pattern by brute force** | Print the first 30 values | [Not a Nim Problem](https://codeforces.com/problemset/problem/2004/E) (2100) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Each move only once per heap** | State: heap and used moves | [Game of Stones](https://codeforces.com/problemset/problem/768/E) (2100) |

### 26. Geometry basics and convex hull

*1 Nov - 7 Nov.* Absent in 2025-26, common before. One person should know it.

- **USACO Guide:** ★ [Geometry Primitives](https://usaco.guide/plat/geo-pri), ★ [Convex Hull](https://usaco.guide/plat/convex-hull)
- **YouKn0wWho:** ☆ [Points, Vectors, Transformations, Dot Products, Cross Products, Precision Issues and Polar Sort(2D)](https://youkn0wwho.academy/topic-list/points_and_vectors_2d), ☆ [Lines, Segments, Rays, Distance and Relation Between Two Structures, Projections and Reflections(2D)](https://youkn0wwho.academy/topic-list/lines_and_segments_2d), ☆ [Polygons(2D)](https://youkn0wwho.academy/topic-list/polygons_2d), ☆ [Convex Hull(2D)](https://youkn0wwho.academy/topic-list/convex_hull_2d)
- **CP-Algorithms:** ☆ [basic-geometry](https://cp-algorithms.com/geometry/basic-geometry.html), ☆ [convex-hull](https://cp-algorithms.com/geometry/convex-hull.html)

| ★ Core variation | How to recognise it | Problem |
|---|---|---|
| ★ **Left or right of a line** | Cross product, in integers | [Point Location Test](https://cses.fi/problemset/task/2189) |
| ★ **Do two segments meet?** | Four orientations and the special cases | [Line Segment Intersection](https://cses.fi/problemset/task/2190) |
| ★ **Area and lattice points** | Shoelace and Pick | [Polygon Lattice Points](https://cses.fi/problemset/task/2193) |
| ★ **Point in a polygon** | Count crossings | [Point in Polygon](https://cses.fi/problemset/task/2192) |
| ★ **Convex hull** | Monotone chain | [Convex Hull](https://cses.fi/problemset/task/2195) |

| ☆ Optional variation | How to recognise it | Problem |
|---|---|---|
| ☆ **Hull of prefix sums** | Best averages | [Water Balance](https://codeforces.com/problemset/problem/1299/C) (2100) |

## Return problems

Solve each one around its date, without looking up its topic. If you can't find the idea in 45 minutes, look up its unit and reread the signs there.

| Around | Problem | Around | Problem |
|---|---|---|---|
| 31 Jan | [Packmen](https://codeforces.com/problemset/problem/847/E) (1800) | 4 Jul | [Hidden Permutations](https://codeforces.com/problemset/problem/1621/C) (1700) |
| 7 Feb | [Sliding Window Median](https://cses.fi/problemset/task/1076) | 11 Jul | [Reachability in Functional Graph](https://atcoder.jp/contests/abc357/tasks/abc357_e) (medium) |
| 14 Feb | [Sheikh (Easy version)](https://codeforces.com/problemset/problem/1732/C1) (1800) | 1 Aug | [Maximum Composition](https://atcoder.jp/contests/abc366/tasks/abc366_f) (medium) |
| 21 Feb | [Reducing Fractions](https://codeforces.com/problemset/problem/222/C) (1800) | 8 Aug | [Contrast](https://atcoder.jp/contests/abc178/tasks/abc178_f) (medium) |
| 28 Feb | [Road Improvement](https://codeforces.com/problemset/problem/638/C) (1800) | 8 Aug | [One-Dimensional Puzzle](https://codeforces.com/problemset/problem/1931/G) (2000) |
| 7 Mar | [Lonely Mountain Dungeons](https://codeforces.com/problemset/problem/1928/D) (1900) | 22 Aug | [Natlan Exploring](https://codeforces.com/problemset/problem/2037/G) (2000) |
| 7 Mar | [Road Reform](https://codeforces.com/problemset/problem/1468/J) (1800) | 5 Sep | [Messages](https://codeforces.com/problemset/problem/1612/E) (2000) |
| 14 Mar | [Xor-Paths](https://codeforces.com/problemset/problem/1006/F) (2100) | 12 Sep | [Roaming](https://atcoder.jp/contests/abc156/tasks/abc156_e) (medium) |
| 21 Mar | [Sheriff's Defense](https://codeforces.com/problemset/problem/2014/F) (2000) | 19 Sep | [Porcelain](https://codeforces.com/problemset/problem/148/E) (1900) |
| 21 Mar | [The Wu](https://codeforces.com/problemset/problem/1017/D) (1900) | 26 Sep | [typewriter](https://atcoder.jp/contests/abc246/tasks/abc246_f) (medium) |
| 28 Mar | [Graph Cost](https://codeforces.com/problemset/problem/1731/E) (2000) | 3 Oct | [Shuffling Songs](https://codeforces.com/problemset/problem/1950/G) (1900) |
| 4 Apr | [Anton and Tree](https://codeforces.com/problemset/problem/734/E) (2100) | 10 Oct | [Assimilation IV](https://codeforces.com/problemset/problem/1525/E) (2100) |
| 4 Apr | [Swaps 2](https://atcoder.jp/contests/arc120/tasks/arc120_c) (medium) | 17 Oct | [Message Transmission Error (hard version)](https://codeforces.com/problemset/problem/2010/C2) (1700) |
| 11 Apr | [Two Sets](https://codeforces.com/problemset/problem/468/B) (2000) | 24 Oct | [Fixed Prefix Permutations](https://codeforces.com/problemset/problem/1792/D) (1700) |
| 18 Apr | [Second Largest Query](https://atcoder.jp/contests/abc343/tasks/abc343_f) (medium) | 24 Oct | [Smithing Skill](https://codeforces.com/problemset/problem/1989/D) (1900) |
| 25 Apr | [Maximum White Subtree](https://codeforces.com/problemset/problem/1324/F) (1800) | 7 Nov | [Sums of Digits](https://codeforces.com/problemset/problem/509/C) (2000) |
| 9 May | [Tufurama](https://codeforces.com/problemset/problem/961/E) (1900) | 7 Nov | [Valuable Paper](https://codeforces.com/problemset/problem/1423/B) (1900) |
| 9 May | [Water Tree](https://codeforces.com/problemset/problem/343/D) (2100) | 14 Nov | [Okabe and El Psy Kongroo](https://codeforces.com/problemset/problem/821/E) (2100) |
| 16 May | [Nearest Excluded Points](https://codeforces.com/problemset/problem/1651/D) (1900) | 21 Nov | [Palindromic characteristics](https://codeforces.com/problemset/problem/835/D) (1900) |
| 23 May | [Boring Segments](https://codeforces.com/problemset/problem/1555/E) (2100) | 21 Nov | [Stoned Game](https://codeforces.com/problemset/problem/1396/B) (1800) |
| 23 May | [Rendez-vous de Marian et Robin](https://codeforces.com/problemset/problem/2014/E) (1800) | 28 Nov | [Counting Squares](https://atcoder.jp/contests/abc275/tasks/abc275_c) (easy) |
| 6 Jun | [Rada and the Chamomile Valley](https://codeforces.com/problemset/problem/2132/F) (2100) | 28 Nov | [Shorten the Array](https://codeforces.com/problemset/problem/2093/G) (1900) |
| 13 Jun | [A and B and Lecture Rooms](https://codeforces.com/problemset/problem/519/E) (2100) | 29 Nov | [Arbitrary Nim](https://atcoder.jp/contests/arc168/tasks/arc168_b) (medium) |
| 20 Jun | [Fox And Names](https://codeforces.com/problemset/problem/510/C) (1600) | 29 Nov | [Convex Quadrilateral](https://atcoder.jp/contests/abc266/tasks/abc266_c) (easy) |
| 27 Jun | [Counting Graphs](https://codeforces.com/problemset/problem/1857/G) (2000) | 29 Nov | [Magic Gems](https://codeforces.com/problemset/problem/1117/D) (2100) |
| 27 Jun | [Water the Trees](https://codeforces.com/problemset/problem/1661/C) (1700) | 29 Nov | [Security Camera 3](https://atcoder.jp/contests/abc274/tasks/abc274_g) (hard) |

## More practice and reference

| Site | Use it for |
|---|---|
| [USACO Guide](https://usaco.guide/) | First explanation of a topic. Gold and Platinum cover most of these units |
| [YouKn0wWho topic list](https://youkn0wwho.academy/topic-list) | Extra problems per topic: take the starred ones |
| [CP-Algorithms](https://cp-algorithms.com/) | Exact algorithms, proofs and code |
| [AtCoder Educational DP Contest](https://atcoder.jp/contests/dp/tasks) | All 26 problems are worth doing over the year |
| [CSES Problem Set](https://cses.fi/problemset/) | Plain versions of the standard techniques |

**How the problems were chosen.** The variations, their signs and the core label are Claude's judgement, from the two topic lists and general knowledge; nobody solved them all first. Every problem was checked by name against the Codeforces, AtCoder and CSES catalogues on 2026-12-20. Numbers are Codeforces ratings; easy, medium and hard are AtCoder difficulty; CSES gives none.
