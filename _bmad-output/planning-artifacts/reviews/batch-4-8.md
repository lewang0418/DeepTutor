# Grade 4 mathematics · Epics 4–8 review

[Approved Epics 1–8 and requirements](../epics.md) · [PRD](../prd.md) · [UX design](../ux-design-specification.md) · [Architecture](../architecture.md)

The review snapshots contain 33 stories and 98 scenarios. The [current plan](../epics.md) contains 62 stories and 187 scenarios after the readiness review added an unresolved-evidence case to Story 6.1.

| Review snapshot | Stories | Scenarios | What to check |
|---|---:|---:|---|
| [Epic 4 · Independent Interactive Learning](epic-4-draft.md) | 11 | 32 | Can Emma finish a lesson and recover her work after a connection loss? |
| [Epic 5 · Adaptive Teaching and Mistake Recovery](epic-5-draft.md) | 6 | 18 | Do two consecutive comparable errors lead to simpler practice and a path back? |
| [Epic 6 · Knowledge Mastery and Retention](epic-6-draft.md) | 7 | 21 | Does assisted work stay separate from independent evidence through the day-seven check? |
| [Epic 7 · Parental Insights and Intervention](epic-7-draft.md) | 5 | 15 | Does a recommendation require three matching observations within 168 hours and clear when evidence expires? |
| [Epic 8 · Motivation and Meaningful Achievements](epic-8-draft.md) | 4 | 12 | Can Emma see why she earned an award without duplicate credit or changes to mastery? |

Epic 8 can proceed independently of Epic 7. The [pilot rules](../prd.md#engagement-and-motivation) now specify 10 XP for qualifying improvement and one explained-correction badge per learner and objective.

## Requirement coverage across all eight epics

The tables list explicit story references, including ranges. Each functional requirement has at least one story in its assigned epic. Shared acceptance conditions also apply. These references support planning review. Implementation and pilot results still need separate verification.

### Functional requirements

| Requirement | Stories |
|---|---|
| FR01 | 1.2, 1.3, 1.4 |
| FR02 | 1.5, 1.7 |
| FR03 | 1.9, 1.11 |
| FR04 | 1.6, 1.8, 1.9, 1.11 |
| FR05 | 1.7 |
| FR06 | 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 1.9, 1.10, 1.11 |
| FR07 | 2.4, 2.5, 2.6, 2.9 |
| FR08 | 2.2, 2.3, 2.5, 2.8, 2.9 |
| FR09 | 2.3, 2.5, 2.9 |
| FR10 | 2.4, 2.6, 2.7 |
| FR11 | 2.7, 2.8 |
| FR12 | 2.8, 2.9 |
| FR13 | 2.1, 2.9 |
| FR14 | 3.1, 3.5, 3.6, 3.7, 3.9 |
| FR15 | 3.2, 3.6, 3.7, 3.9 |
| FR16 | 3.2, 3.6, 3.7 |
| FR17–18 | 3.3, 3.4, 3.6, 3.7 |
| FR19 | 3.1, 3.2, 3.5, 3.6, 3.8, 3.9, 4.4 |
| FR20 | 3.5, 3.8, 3.9, 4.4 |
| FR21 | 4.1, 4.3, 4.4, 4.10, 4.11 |
| FR22 | 4.5, 4.11 |
| FR23 | 4.2, 4.4, 4.6, 4.8, 4.11 |
| FR24 | 4.9, 5.1, 5.3 |
| FR25 | 5.3 |
| FR26 | 4.7, 4.8, 4.9, 4.11 |
| FR27 | 4.5, 4.9, 4.11, 5.5 |
| FR28 | 4.2, 4.6, 4.7, 4.8, 4.9, 4.11 |
| FR29 | 5.1, 5.2, 7.3 |
| FR30 | 5.6 |
| FR31 | 5.3, 5.6 |
| FR32 | 5.4 |
| FR33 | 5.5, 5.6 |
| FR34 | 6.2, 6.3, 6.4, 6.6, 6.7 |
| FR35 | 6.1, 6.2, 6.3, 6.4, 6.6, 6.7 |
| FR36 | 6.1, 6.2, 6.3, 6.6, 6.7 |
| FR37 | 6.5, 6.6, 6.7 |
| FR38 | 6.4, 6.5, 6.7 |
| FR39 | 8.1, 8.4 |
| FR40 | 8.2, 8.4 |
| FR41 | 8.3, 8.4 |
| FR42 | 8.1, 8.2, 8.4 |
| FR43 | 7.1, 7.2, 7.5 |
| FR44 | 7.3, 7.4, 7.5 |
| FR45 | 7.4, 7.5 |
| FR46 | 4.3, 4.5, 4.6, 4.10, 4.11, 5.5 |

### Non-functional requirements

| Requirement | Stories |
|---|---|
| NFR01–02 | 4.1 |
| NFR03 | 4.2 |
| NFR04 | 4.9 |
| NFR05 | 4.3, 4.10 |
| NFR06 | 2.5 |
| NFR07 | 7.1, 7.5 |
| NFR08 | 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.9, 1.10, 1.11, 2.9, 3.5, 3.7, 3.9, 7.1, 7.2, 7.5, 8.2 |
| NFR09 | 1.1, 1.2, 1.3, 1.4, 1.5, 1.8, 1.9, 1.10, 3.7, 3.9, 7.1, 7.2, 7.5 |
| NFR10 | 1.6, 1.8, 2.6, 3.5, 3.9, 4.5, 4.10, 7.2 |
| NFR11 | 1.2, 1.8 |
| NFR12 | 1.8 |
| NFR13 | 1.6, 1.7, 1.9, 1.11, 5.2, 5.4, 6.1, 6.7, 7.2, 7.3 |
| NFR14 | 1.4, 1.10, 3.9, 4.3, 7.1, 7.5 |
| NFR15 | 2.6, 2.7, 2.9 |
| NFR16 | 4.7, 4.8, 4.9, 5.3 |
| NFR17 | 2.4, 2.6, 2.8, 2.9, 3.5, 3.8, 4.4, 4.7, 4.8, 4.9, 5.3 |
| NFR18 | 2.7, 2.8, 3.5, 3.8, 3.9, 4.4, 4.7, 4.8, 4.9, 5.1, 5.3, 5.5, 5.6 |
| NFR19 | 4.7, 4.8, 4.9, 5.1, 5.3 |
| NFR20 | 3.2, 4.2, 4.5, 4.8, 4.9, 5.1, 5.2, 5.4, 5.5, 6.1, 6.2, 6.3, 6.6, 6.7, 7.2, 7.3, 8.1, 8.2, 8.4 |
| NFR21 | 1.11, 2.5, 2.9, 4.3, 4.10, 5.5, 6.5, 8.1 |
| NFR22 | 1.3, 1.7, 2.5, 3.6, 4.2, 4.3, 4.10, 5.4, 5.5, 5.6, 6.1, 6.5, 6.6, 7.3, 7.5, 8.1, 8.2, 8.4 |
| NFR23 | 2.5, 2.6, 4.3, 4.5, 4.10, 5.5, 6.5 |
| NFR24 | 3.4, 3.7, 3.9, 4.1, 4.3, 4.10, 4.11, 5.5, 5.6, 6.5, 8.4 |
| NFR25 | 1.1, 1.5, 3.8, 4.11, 6.7 |
| NFR26 | 1.1, 3.8, 4.11, 6.7 |
| NFR27 | 3.6, 7.4 |
| NFR28 | 2.5, 3.4, 4.10, 4.11, 7.5 |
| NFR29–30 | 1.1, 1.11 |

### UX requirements

| Requirement | Stories |
|---|---|
| UX-DR1–02 | 1.1, 4.1 |
| UX-DR3 | 1.1, 1.2, 1.4, 3.7, 4.1 |
| UX-DR4 | 1.5 |
| UX-DR5 | 2.3, 2.7, 2.8, 2.9 |
| UX-DR6 | 3.1, 3.2, 3.6 |
| UX-DR7 | 4.1, 4.9, 5.1 |
| UX-DR8 | 5.1, 5.2, 5.5, 5.6 |
| UX-DR9 | 6.5, 6.6 |
| UX-DR10 | 7.1, 7.4 |
| UX-DR11–15 | 1.1 |
| UX-DR16 | 1.1, 2.1 |
| UX-DR17–25 | 1.1 |
| UX-DR26 | 1.3, 1.5, 1.7, 1.9 |
| UX-DR27 | 1.4, 1.6, 1.7, 1.8, 3.3 |
| UX-DR28 | 2.2, 2.3, 2.4, 2.5 |
| UX-DR29 | 2.6, 2.7, 2.8 |
| UX-DR30 | 3.1 |
| UX-DR31 | 3.2, 3.3 |
| UX-DR32 | 3.6 |
| UX-DR33 | 7.1, 7.2, 7.5 |
| UX-DR34 | 7.4 |
| UX-DR35–36 | 4.1 |
| UX-DR37 | 4.1, 4.7 |
| UX-DR38 | 3.8, 4.4 |
| UX-DR39 | 4.5 |
| UX-DR40 | 4.2, 4.6 |
| UX-DR41 | 5.1, 5.3 |
| UX-DR42 | 4.2, 4.8 |
| UX-DR43 | 4.11 |
| UX-DR44 | 6.4, 6.5 |
| UX-DR45 | 6.2, 6.3, 6.4, 6.6, 6.7, 7.2 |
| UX-DR46 | 4.1, 4.11, 6.7 |
| UX-DR47 | 3.3, 3.4, 3.7, 4.1, 4.11 |
| UX-DR48 | 8.2 |
| UX-DR49 | 4.8, 5.3 |
| UX-DR50 | 4.3, 4.10 |
| UX-DR51 | 3.1, 3.5, 3.7, 4.4, 4.7 |
| UX-DR52 | 2.3, 4.6 |
| UX-DR53 | 2.3, 4.2, 4.6 |
| UX-DR54–55 | 4.6 |
| UX-DR56 | 2.2, 2.3 |
| UX-DR57 | 4.6 |
| UX-DR58 | 4.2 |
| UX-DR59 | 4.1 |
| UX-DR60 | 4.3 |
| UX-DR61 | 4.5 |
| UX-DR62 | 5.1 |
| UX-DR63 | 4.6 |
| UX-DR64 | 5.2, 5.4 |
| UX-DR65 | 6.1, 6.2, 6.4, 6.7, 8.1, 8.2 |
| UX-DR66 | 4.11, 8.3 |
| UX-DR67 | 2.2, 2.3, 2.4 |
| UX-DR68 | 2.6, 2.7, 2.8 |
| UX-DR69 | 3.6 |
| UX-DR70 | 1.3, 7.1, 7.2, 7.5 |
| UX-DR71 | 7.3, 7.4 |
| UX-DR72 | 7.4 |
| UX-DR73 | 1.6, 1.7, 1.8, 1.9, 1.11 |
| UX-DR74 | 4.1 |
| UX-DR75 | 4.5 |
| UX-DR76 | 4.2, 5.2 |
| UX-DR77 | 4.8, 6.3 |
| UX-DR78 | 6.5, 6.6 |
| UX-DR79 | 7.4 |
| UX-DR80 | 8.3, 8.4 |
| UX-DR81 | 4.1 |
| UX-DR82 | 3.2, 3.7, 4.1 |
| UX-DR83 | 4.4 |
| UX-DR84 | 4.2 |
| UX-DR85 | 4.5 |
| UX-DR86 | 4.9, 5.1 |
| UX-DR87 | 5.3 |
| UX-DR88 | 5.4 |
| UX-DR89 | 4.6, 4.8, 5.4 |
| UX-DR90 | 5.5, 5.6, 6.3 |
| UX-DR91 | 8.1, 8.2, 8.3 |
| UX-DR92 | 4.11 |
| UX-DR93 | 6.5, 6.6 |
| UX-DR94 | 4.1 |
| UX-DR95 | 4.3 |
| UX-DR96 | 4.5 |
| UX-DR97 | 4.9, 5.1 |
| UX-DR98 | 4.2 |
| UX-DR99 | 4.9 |
| UX-DR100 | 4.11 |
| UX-DR101 | 6.5 |
| UX-DR102 | 3.6 |
| UX-DR103 | 7.4 |
| UX-DR104–105 | 3.7, 4.1 |
| UX-DR106 | 4.3 |
| UX-DR107 | 3.8, 4.4, 4.6 |
| UX-DR108 | 4.9, 5.1, 5.3 |
| UX-DR109 | 3.5, 3.9, 4.4, 4.7, 5.5 |
| UX-DR110 | 3.2, 4.11, 6.1, 6.3, 6.7, 8.1, 8.4 |
| UX-DR111 | 4.3, 4.10 |
| UX-DR112 | 3.3, 3.4, 4.11, 5.5, 5.6 |
| UX-DR113 | 4.6 |
| UX-DR114 | 4.5 |
| UX-DR115 | 7.3, 7.4 |
| UX-DR116 | 4.2, 5.2, 5.4 |
| UX-DR117 | 4.2, 5.2, 5.4, 7.3 |
| UX-DR118 | 4.7 |
| UX-DR119 | 3.4, 4.11, 5.6, 8.4 |
| UX-DR120 | 8.1, 8.3, 8.4 |
| UX-DR121 | 6.2, 6.4, 6.6, 6.7, 8.4 |
| UX-DR122 | 4.9, 5.1, 5.5 |
| UX-DR123 | 8.3, 8.4 |
| UX-DR124 | 4.5 |
| UX-DR125 | 1.6, 1.7, 6.1, 7.2 |
| UX-DR126 | 4.7, 5.4, 8.3 |
| UX-DR127 | 7.1, 7.2, 7.4, 7.5 |
| UX-DR128 | 4.2 |
| UX-DR129 | 4.2, 5.2, 5.4 |
| UX-DR130 | 5.3, 5.6 |
| UX-DR131 | 4.8, 6.1, 8.1, 8.3 |
| UX-DR132 | 6.2, 6.3, 6.6, 6.7, 8.3 |
| UX-DR133 | 4.2, 4.10, 8.3 |
| UX-DR134–135 | 4.11, 8.3 |
| UX-DR136 | 7.3, 7.4 |
| UX-DR137–138 | 4.1 |
| UX-DR139–140 | 4.2 |
| UX-DR141–142 | 4.11 |
| UX-DR143 | 6.2, 6.4, 6.7 |
| UX-DR144 | 8.2, 8.3 |
| UX-DR145 | 4.2 |
| UX-DR146–148 | 4.1 |
| UX-DR149 | 4.9 |
| UX-DR150–151 | 4.5, 4.11 |
| UX-DR152–154 | 4.11 |
| UX-DR155–164 | 4.1 |
| UX-DR165–167 | 4.11 |
| UX-DR168 | 4.10, 4.11 |
| UX-DR169–170 | 4.11 |
| UX-DR171 | 4.3, 4.10, 4.11, 5.5 |
| UX-DR172 | 4.5, 4.11 |
| UX-DR173 | 3.5, 3.9, 4.7, 4.11 |
| UX-DR174 | 4.11, 8.3 |
| UX-DR175–176 | 4.11 |
| UX-DR177 | 3.6, 4.2 |
| UX-DR178 | 3.6, 4.9, 5.1 |
| UX-DR179 | 4.5 |
| UX-DR180 | 1.9 |
| UX-DR181 | 2.4, 2.5, 4.2 |
| UX-DR182 | 3.7, 4.1 |
| UX-DR183 | 1.5, 2.1, 3.2, 3.3 |
| UX-DR184 | 1.3, 1.5, 1.6, 1.8, 2.1, 3.2, 3.3 |
| UX-DR185 | 1.5, 1.6, 1.8, 2.1, 3.2, 3.3 |
| UX-DR186 | 1.3, 1.5, 2.1, 3.1, 3.2, 3.3 |
| UX-DR187 | 1.3, 1.5, 2.1, 2.2, 2.4, 3.1, 3.2, 3.3, 3.9 |
| UX-DR188 | 2.7, 2.8, 3.1 |
| UX-DR189 | 3.6 |
| UX-DR190 | 1.9, 3.9 |
| UX-DR191 | 1.3, 1.5, 1.6, 1.8, 2.1, 3.2 |
| UX-DR192 | 1.1 |
| UX-DR193 | 1.1, 1.2, 1.4, 1.7, 1.10 |
| UX-DR194 | 1.1, 1.10 |
| UX-DR195 | 1.2, 1.10, 7.1 |
| UX-DR196 | 4.3 |
| UX-DR197 | 3.8, 4.4 |
| UX-DR198 | 1.10, 3.7, 3.9, 4.3 |
| UX-DR199 | 1.1 |
| UX-DR200 | 4.5 |
| UX-DR201 | 4.9, 5.1 |
| UX-DR202 | 4.9, 5.3 |
| UX-DR203 | 3.8, 4.4 |
| UX-DR204 | 3.6 |
| UX-DR205 | 1.9, 3.9 |
| UX-DR206 | 3.4, 4.11 |
| UX-DR207 | 8.3 |
| UX-DR208 | 4.1 |
| UX-DR209 | 4.1, 4.11, 6.5 |
| UX-DR210 | 2.1 |
| UX-DR211 | 2.5, 2.6 |
| UX-DR212 | 2.7, 2.8 |
| UX-DR213 | 4.1 |
| UX-DR214 | 2.3, 2.5, 4.3, 4.10 |
| UX-DR215 | 2.5, 4.10 |
| UX-DR216 | 6.2, 6.4, 6.5, 6.7, 7.2 |
| UX-DR217 | 2.1, 2.9, 3.7 |
| UX-DR218 | 3.7 |
| UX-DR219 | 2.9, 3.1, 3.7 |
| UX-DR220 | 3.7 |
| UX-DR221 | 2.9, 3.7 |
| UX-DR222 | 2.1, 2.9, 3.5, 3.7 |
| UX-DR223–228 | 1.1, 4.11 |
| UX-DR229–230 | 1.1, 3.8, 4.4, 4.11 |
| UX-DR231 | 1.1, 4.6, 4.11 |
| UX-DR232–236 | 1.1, 4.11 |
| UX-DR237–239 | 4.11 |
| UX-DR240 | 2.7, 4.2, 4.11, 6.7, 8.2 |
| UX-DR241 | 4.11, 8.3 |
| UX-DR242–243 | 3.8, 4.8, 4.11, 5.3 |
| UX-DR244 | 4.6, 4.8, 4.11, 5.3 |
| UX-DR245 | 1.5, 4.5, 4.11 |
| UX-DR246 | 1.4, 1.5, 2.2, 2.7, 4.2, 4.11 |
| UX-DR247 | 4.11 |
| UX-DR248 | 1.9, 2.8, 3.8, 4.4, 4.11 |
| UX-DR249 | 4.11 |
| UX-DR250 | 2.2, 4.11 |
| UX-DR251 | 4.11 |
| UX-DR252–253 | 4.6 |
| UX-DR254 | 4.6, 4.11 |
| UX-DR255–257 | 4.11 |
| UX-DR258 | 2.3 |
| UX-DR259 | 4.11 |
| UX-DR260 | 4.3, 4.10 |
| UX-DR261 | 7.4 |
| UX-DR262 | 1.10, 1.11, 3.9, 4.3, 4.10, 7.5 |
