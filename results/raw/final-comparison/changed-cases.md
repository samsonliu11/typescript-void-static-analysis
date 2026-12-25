# Every decision that differs from `fc90becff`

712 different programs were linted with each build, each in a program of its own. 542 have identical messages in all three builds. The 170 below differ; in every one an invalid `void` should be reported once. The last column says what a search without limits needed (counting stopped at 20,000 types). Members in another order are listed as `order 2` and so on.

## Lost by both candidates: 9

| Set | Case | Program | What it takes |
| --- | --- | --- | --- |
| members: total | T3 | 49 types from each of 52 declarations in one method | 5,097 different types |
| members: total | T4 | 49 types from each of 110 declarations in one method | 10,781 different types |
| members: total | T13 | 1 field on a fan of 85 declarations | 5,183 different types |
| members: shared | S5 | 1 member with one type from a fan of 100 declarations | 6,143 different types |
| members: shared | S6 | 10 members with one type from a fan of 100 declarations | 6,143 different types |
| members: shared | S7 | 100 members with one type from a fan of 100 declarations | 6,143 different types |
| own: total | OT3 | one method, 52 declarations x 49 | 5,097 different types |
| own: total | OT4 | one method, 110 declarations x 49 | 10,781 different types |
| own: shared | OS3 | 100 methods, one type of 3,200 parts | 6,142 different types |

## Found by both candidates: 145

| Set | Case | Program | What it takes |
| --- | --- | --- | --- |
| 8 many fields | M51a | 51 fields whose initializers mention this | 51 types from one declaration in the class |
| 8 many fields | M60a | 60 fields whose initializers mention this | 60 types from one declaration in the class |
| members: boundary | B49.4 | 49 fields with two types each | 98 types from one declaration in the class |
| members: boundary | B49.4 order 2 | 49 fields with two types each | 98 types from one declaration in the class |
| members: boundary | B49.4 order 3 | 49 fields with two types each | 98 types from one declaration in the class |
| members: boundary | B49.4 order 4 | 49 fields with two types each | 98 types from one declaration in the class |
| members: boundary | B50.4 | 50 fields with two types each | 100 types from one declaration in the class |
| members: boundary | B50.4 order 2 | 50 fields with two types each | 100 types from one declaration in the class |
| members: boundary | B50.4 order 3 | 50 fields with two types each | 100 types from one declaration in the class |
| members: boundary | B50.4 order 4 | 50 fields with two types each | 100 types from one declaration in the class |
| members: boundary | B51.1 | 51 fields | 51 types from one declaration in the class |
| members: boundary | B51.1 order 2 | 51 fields | 51 types from one declaration in the class |
| members: boundary | B51.1 order 3 | 51 fields | 51 types from one declaration in the class |
| members: boundary | B51.1 order 4 | 51 fields | 51 types from one declaration in the class |
| members: boundary | B51.4 | 51 fields with two types each | 102 types from one declaration in the class |
| members: boundary | B51.4 order 2 | 51 fields with two types each | 102 types from one declaration in the class |
| members: boundary | B51.4 order 3 | 51 fields with two types each | 102 types from one declaration in the class |
| members: boundary | B51.4 order 4 | 51 fields with two types each | 102 types from one declaration in the class |
| members: boundary | B51.5 | 51 fields that use T invalidly | 51 types from one declaration in the class |
| members: boundary | B51.5 order 2 | 51 fields that use T invalidly | 51 types from one declaration in the class |
| members: boundary | B51.5 order 3 | 51 fields that use T invalidly | 51 types from one declaration in the class |
| members: boundary | B51.5 order 4 | 51 fields that use T invalidly | 51 types from one declaration in the class |
| members: boundary | B51.6 | 51 fields that pass T on, invalid | 51 types from one declaration in the class |
| members: boundary | B51.6 order 2 | 51 fields that pass T on, invalid | 51 types from one declaration in the class |
| members: boundary | B51.6 order 3 | 51 fields that pass T on, invalid | 51 types from one declaration in the class |
| members: boundary | B51.6 order 4 | 51 fields that pass T on, invalid | 51 types from one declaration in the class |
| members: boundary | B51.11 | 51 methods | 51 types from one declaration in the class |
| members: boundary | B51.11 order 2 | 51 methods | 51 types from one declaration in the class |
| members: boundary | B51.11 order 3 | 51 methods | 51 types from one declaration in the class |
| members: boundary | B51.11 order 4 | 51 methods | 51 types from one declaration in the class |
| members: boundary | B51.13 | 51 members, fields and methods in turn | 51 types from one declaration in the class |
| members: boundary | B51.13 order 2 | 51 members, fields and methods in turn | 51 types from one declaration in the class |
| members: boundary | B51.13 order 3 | 51 members, fields and methods in turn | 51 types from one declaration in the class |
| members: boundary | B51.13 order 4 | 51 members, fields and methods in turn | 51 types from one declaration in the class |
| members: boundary | B100.1 | 100 fields | 100 types from one declaration in the class |
| members: boundary | B100.1 order 2 | 100 fields | 100 types from one declaration in the class |
| members: boundary | B100.1 order 3 | 100 fields | 100 types from one declaration in the class |
| members: boundary | B100.1 order 4 | 100 fields | 100 types from one declaration in the class |
| members: boundary | B100.4 | 100 fields with two types each | 200 types from one declaration in the class |
| members: boundary | B100.4 order 2 | 100 fields with two types each | 200 types from one declaration in the class |
| members: boundary | B100.4 order 3 | 100 fields with two types each | 200 types from one declaration in the class |
| members: boundary | B100.4 order 4 | 100 fields with two types each | 200 types from one declaration in the class |
| members: boundary | B100.5 | 100 fields that use T invalidly | 100 types from one declaration in the class |
| members: boundary | B100.5 order 2 | 100 fields that use T invalidly | 100 types from one declaration in the class |
| members: boundary | B100.5 order 3 | 100 fields that use T invalidly | 100 types from one declaration in the class |
| members: boundary | B100.5 order 4 | 100 fields that use T invalidly | 100 types from one declaration in the class |
| members: boundary | B100.6 | 100 fields that pass T on, invalid | 100 types from one declaration in the class |
| members: boundary | B100.6 order 2 | 100 fields that pass T on, invalid | 100 types from one declaration in the class |
| members: boundary | B100.6 order 3 | 100 fields that pass T on, invalid | 100 types from one declaration in the class |
| members: boundary | B100.6 order 4 | 100 fields that pass T on, invalid | 100 types from one declaration in the class |
| members: boundary | B100.11 | 100 methods | 100 types from one declaration in the class |
| members: boundary | B100.11 order 2 | 100 methods | 100 types from one declaration in the class |
| members: boundary | B100.11 order 3 | 100 methods | 100 types from one declaration in the class |
| members: boundary | B100.11 order 4 | 100 methods | 100 types from one declaration in the class |
| members: boundary | B100.13 | 100 members, fields and methods in turn | 100 types from one declaration in the class |
| members: boundary | B100.13 order 2 | 100 members, fields and methods in turn | 100 types from one declaration in the class |
| members: boundary | B100.13 order 3 | 100 members, fields and methods in turn | 100 types from one declaration in the class |
| members: boundary | B100.13 order 4 | 100 members, fields and methods in turn | 100 types from one declaration in the class |
| members: boundary | B500.1 | 500 fields | 500 types from one declaration in the class |
| members: boundary | B500.1 order 2 | 500 fields | 500 types from one declaration in the class |
| members: boundary | B500.1 order 3 | 500 fields | 500 types from one declaration in the class |
| members: boundary | B500.1 order 4 | 500 fields | 500 types from one declaration in the class |
| members: boundary | B500.4 | 500 fields with two types each | 1000 types from one declaration in the class |
| members: boundary | B500.4 order 2 | 500 fields with two types each | 1000 types from one declaration in the class |
| members: boundary | B500.4 order 3 | 500 fields with two types each | 1000 types from one declaration in the class |
| members: boundary | B500.4 order 4 | 500 fields with two types each | 1000 types from one declaration in the class |
| members: boundary | B500.5 | 500 fields that use T invalidly | 500 types from one declaration in the class |
| members: boundary | B500.5 order 2 | 500 fields that use T invalidly | 500 types from one declaration in the class |
| members: boundary | B500.5 order 3 | 500 fields that use T invalidly | 500 types from one declaration in the class |
| members: boundary | B500.5 order 4 | 500 fields that use T invalidly | 500 types from one declaration in the class |
| members: boundary | B500.6 | 500 fields that pass T on, invalid | 500 types from one declaration in the class |
| members: boundary | B500.6 order 2 | 500 fields that pass T on, invalid | 500 types from one declaration in the class |
| members: boundary | B500.6 order 3 | 500 fields that pass T on, invalid | 500 types from one declaration in the class |
| members: boundary | B500.6 order 4 | 500 fields that pass T on, invalid | 500 types from one declaration in the class |
| members: boundary | B500.11 | 500 methods | 500 types from one declaration in the class |
| members: boundary | B500.11 order 2 | 500 methods | 500 types from one declaration in the class |
| members: boundary | B500.11 order 3 | 500 methods | 500 types from one declaration in the class |
| members: boundary | B500.11 order 4 | 500 methods | 500 types from one declaration in the class |
| members: boundary | B500.13 | 500 members, fields and methods in turn | 500 types from one declaration in the class |
| members: boundary | B500.13 order 2 | 500 members, fields and methods in turn | 500 types from one declaration in the class |
| members: boundary | B500.13 order 3 | 500 members, fields and methods in turn | 500 types from one declaration in the class |
| members: boundary | B500.13 order 4 | 500 members, fields and methods in turn | 500 types from one declaration in the class |
| members: boundary | B1000.1 | 1000 fields | 1000 types from one declaration in the class |
| members: boundary | B1000.1 order 2 | 1000 fields | 1000 types from one declaration in the class |
| members: boundary | B1000.1 order 3 | 1000 fields | 1000 types from one declaration in the class |
| members: boundary | B1000.4 | 1000 fields with two types each | 2000 types from one declaration in the class |
| members: boundary | B1000.4 order 2 | 1000 fields with two types each | 2000 types from one declaration in the class |
| members: boundary | B1000.4 order 3 | 1000 fields with two types each | 2000 types from one declaration in the class |
| members: boundary | B1000.5 | 1000 fields that use T invalidly | 1000 types from one declaration in the class |
| members: boundary | B1000.5 order 2 | 1000 fields that use T invalidly | 1000 types from one declaration in the class |
| members: boundary | B1000.5 order 3 | 1000 fields that use T invalidly | 1000 types from one declaration in the class |
| members: boundary | B1000.6 | 1000 fields that pass T on, invalid | 1000 types from one declaration in the class |
| members: boundary | B1000.6 order 2 | 1000 fields that pass T on, invalid | 1000 types from one declaration in the class |
| members: boundary | B1000.6 order 3 | 1000 fields that pass T on, invalid | 1000 types from one declaration in the class |
| members: boundary | B1000.11 | 1000 methods | 1000 types from one declaration in the class |
| members: boundary | B1000.11 order 2 | 1000 methods | 1000 types from one declaration in the class |
| members: boundary | B1000.11 order 3 | 1000 methods | 1000 types from one declaration in the class |
| members: boundary | B1000.13 | 1000 members, fields and methods in turn | 1000 types from one declaration in the class |
| members: boundary | B1000.13 order 2 | 1000 members, fields and methods in turn | 1000 types from one declaration in the class |
| members: boundary | B1000.13 order 3 | 1000 members, fields and methods in turn | 1000 types from one declaration in the class |
| members: total | T5 | 1000 fields of 3 types | 2000 types from one declaration in the class |
| members: total | T6 | 1600 fields of 3 types | 3200 types from one declaration in the class |
| members: total | T9 | 2400 fields of 2 types | 2400 types from one declaration in the class |
| members: total | T11 | 1000 fields and 100 methods of 2 types | 1100 types from one declaration in the class |
| members: adversarial | A21 | 60 fields that hold a recursive interface | 60 types from one declaration in the class |
| members: adversarial | A23 | 60 fields that hold this | 60 types from one declaration in the class |
| members: adversarial | A24 | 60 fields that hold a new instance of the class | 60 types from one declaration in the class |
| own: 78 boundaries | 49.4 | 49 fields, two refs each | 98 types from one declaration in the class |
| own: 78 boundaries | 50.4 | 50 fields, two refs each | 100 types from one declaration in the class |
| own: 78 boundaries | 51.1 | 51 fields | 51 types from one declaration in the class |
| own: 78 boundaries | 51.4 | 51 fields, two refs each | 102 types from one declaration in the class |
| own: 78 boundaries | 51.5 | 51 fields that use T invalidly | 51 types from one declaration in the class |
| own: 78 boundaries | 51.6 | 51 fields that pass T on, invalid | 51 types from one declaration in the class |
| own: 78 boundaries | 51.11 | 51 methods | 51 types from one declaration in the class |
| own: 78 boundaries | 51.13 | 51 fields and methods, half each | 51 types from one declaration in the class |
| own: 78 boundaries | 100.1 | 100 fields | 100 types from one declaration in the class |
| own: 78 boundaries | 100.4 | 100 fields, two refs each | 200 types from one declaration in the class |
| own: 78 boundaries | 100.5 | 100 fields that use T invalidly | 100 types from one declaration in the class |
| own: 78 boundaries | 100.6 | 100 fields that pass T on, invalid | 100 types from one declaration in the class |
| own: 78 boundaries | 100.11 | 100 methods | 100 types from one declaration in the class |
| own: 78 boundaries | 100.13 | 100 fields and methods, half each | 100 types from one declaration in the class |
| own: 78 boundaries | 500.1 | 500 fields | 500 types from one declaration in the class |
| own: 78 boundaries | 500.4 | 500 fields, two refs each | 1000 types from one declaration in the class |
| own: 78 boundaries | 500.5 | 500 fields that use T invalidly | 500 types from one declaration in the class |
| own: 78 boundaries | 500.6 | 500 fields that pass T on, invalid | 500 types from one declaration in the class |
| own: 78 boundaries | 500.11 | 500 methods | 500 types from one declaration in the class |
| own: 78 boundaries | 500.13 | 500 fields and methods, half each | 500 types from one declaration in the class |
| own: 78 boundaries | 1000.1 | 1000 fields | 1000 types from one declaration in the class |
| own: 78 boundaries | 1000.4 | 1000 fields, two refs each | 2000 types from one declaration in the class |
| own: 78 boundaries | 1000.5 | 1000 fields that use T invalidly | 1000 types from one declaration in the class |
| own: 78 boundaries | 1000.6 | 1000 fields that pass T on, invalid | 1000 types from one declaration in the class |
| own: 78 boundaries | 1000.11 | 1000 methods | 1000 types from one declaration in the class |
| own: 78 boundaries | 1000.13 | 1000 fields and methods, half each | 1000 types from one declaration in the class |
| own: adversarial | OA16 | recursive interface in 60 fields | 60 types from one declaration in the class |
| own: adversarial | OA18 | 60 fields that hold `this` | 60 types from one declaration in the class |
| own: adversarial | OA19 | class that makes itself, 60 fields | 60 types from one declaration in the class |
| own: minimal | OM2 | 51 fields: f = ref({ k0: this.n }) | 51 types from one declaration in the class |
| own: minimal | OM3 | 51 fields, all of one shape: f = ref({ n: this.n }) | 51 types from one declaration in the class |
| own: minimal | OM8 | 51 fields, `this` only inside a callback body | 51 types from one declaration in the class |
| own: minimal | OM10 | 51 methods | 51 types from one declaration in the class |
| own: minimal | OM11 | 26 fields and 25 methods | 51 types from one declaration in the class |
| own: total | OT5 | 1000 fields of 3 types | 2000 types from one declaration in the class |
| own: total | OT6 | 1600 fields of 3 types | 3200 types from one declaration in the class |
| own: total | OT9 | 2400 fields of 2 types | 2400 types from one declaration in the class |
| own: total | OT11 | 1000 fields of 2 types and 100 methods of 2 | 1100 types from one declaration in the class |

## Found only by 3b4194e56: 16

| Set | Case | Program | What it takes |
| --- | --- | --- | --- |
| 12 probes | P12 | 51 inferred types from one declaration, T only in a required parameter | 51 types from one declaration in the class; 51 in one member |
| 17 finite types | N3 | 51 types side by side | 51 types from one declaration in the class; 51 in one member |
| 17 finite types | N4 | 100 types side by side | 100 types from one declaration in the class; 100 in one member |
| 17 finite types | N5 | 500 types side by side | 500 types from one declaration in the class; 500 in one member |
| 17 finite types | N6 | 1000 types side by side | 1000 types from one declaration in the class; 1000 in one member |
| 17 finite types | N7 | 1002 types side by side | 1002 types from one declaration in the class; 1002 in one member |
| 17 finite types | N16 | doubling chain of 9 declarations, 511 types | 256 types from one declaration in the class; 256 in one member |
| members: boundary | B51.9 | 51 types in one field | 51 types from one declaration in the class; 51 in one member |
| members: boundary | B100.9 | 100 types in one field | 100 types from one declaration in the class; 100 in one member |
| members: boundary | B500.9 | 500 types in one field | 500 types from one declaration in the class; 500 in one member |
| members: boundary | B1000.9 | 1000 types in one field | 1000 types from one declaration in the class; 1000 in one member |
| own: 78 boundaries | 51.9 | one field with 51 refs | 51 types from one declaration in the class; 51 in one member |
| own: 78 boundaries | 100.9 | one field with 100 refs | 100 types from one declaration in the class; 100 in one member |
| own: 78 boundaries | 500.9 | one field with 500 refs | 500 types from one declaration in the class; 500 in one member |
| own: 78 boundaries | 1000.9 | one field with 1000 refs | 1000 types from one declaration in the class; 1000 in one member |
| own: minimal | OM9 | one field that holds 51 refs | 51 types from one declaration in the class; 51 in one member |

## Found only by a30589dd9: 0

None.

## Missed by all three builds: 43

| Set | Case | Program | What it takes |
| --- | --- | --- | --- |
| 97 cases | C4 | direct call: parameter followed by one with a default | not a limit: the rule does not cover this pattern |
| 97 cases | C5 | direct call: parameter followed by a rest array (upstream PR test) | not a limit: the rule does not cover this pattern |
| 97 cases | C6 | parameter followed by a required tuple rest (Section 11.3) | not a limit: the rule does not cover this pattern |
| 97 cases | C8 | parameter followed by a generic rest defaulting to a required tuple | not a limit: the rule does not cover this pattern |
| 97 cases | C15 | direct construction: constructor parameter property | not a limit: the rule does not cover this pattern |
| 97 cases | C19 | documentation example resolve<void>() (v2.0.0 docs, Correct tab) | not a limit: the rule does not cover this pattern |
| 97 cases | H7 | call with T only as a callback parameter | not a limit: the rule does not cover this pattern |
| 12 probes | P3 | new of a class expression held by a variable | not a limit: the rule does not cover this pattern |
| 17 finite types | N9 | 51 types nested | 51 types from one declaration in the class; 51 in one member |
| 17 finite types | N10 | 100 types nested | 100 types from one declaration in the class; 100 in one member |
| 17 finite types | N11 | 500 types nested | 500 types from one declaration in the class; 500 in one member |
| 17 finite types | N14 | 80 types from one declaration, two levels | 80 types from one declaration in the class; 80 in one member |
| members: boundary | B51.8 | 51 fields built on each other | 51 types from one declaration in the class; 51 in one member |
| members: boundary | B100.8 | 100 fields built on each other | 100 types from one declaration in the class; 100 in one member |
| members: boundary | B500.8 | 500 fields built on each other | 500 types from one declaration in the class; 500 in one member |
| members: boundary | B1000.8 | 1000 fields built on each other | 1000 types from one declaration in the class; 1000 in one member |
| members: total | T7 | 1700 fields of 3 types | 3400 types from one declaration in the class; 5,100 different types |
| members: total | T8 | 2500 fields of 3 types | 5000 types from one declaration in the class; 7,500 different types |
| members: total | T10 | 2600 fields of 2 types | 2600 types from one declaration in the class; 5,200 different types |
| members: adversarial | A11 | 100 fields on a line of 100 declarations | 100 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A12 | 300 fields on a line of 300 declarations | at least 20,000 different types |
| members: adversarial | A13 | 20 fields on a fan of 50 declarations | 224 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A14 | 10 fields on a fan of 100 declarations | 128 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A15 | 25 fields on a fan of 100 declarations | 128 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A16 | 50 fields on a fan of 100 declarations | 128 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A17 | 100 fields on a fan of 25 declarations | 480 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A18 | 100 fields on a fan of 50 declarations | 224 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A19 | 100 fields on a fan of 100 declarations | 128 types from one declaration in the class; at least 20,000 different types |
| members: adversarial | A20 | 100 methods on a fan of 100 declarations | 128 types from one declaration in the class; at least 20,000 different types |
| members: order | Q2 | 60 methods built on each other | 60 types from one declaration in the class; 60 in one member |
| members: order | Q2 order 2 | 60 methods built on each other | 60 types from one declaration in the class; 60 in one member |
| own: 78 boundaries | 51.8 | 51 fields built on each other | 51 types from one declaration in the class; 51 in one member |
| own: 78 boundaries | 100.8 | 100 fields built on each other | 100 types from one declaration in the class; 100 in one member |
| own: 78 boundaries | 500.8 | 500 fields built on each other | 500 types from one declaration in the class; 500 in one member |
| own: 78 boundaries | 1000.8 | 1000 fields built on each other | 1000 types from one declaration in the class; 1000 in one member |
| own: adversarial | OA11 | 100 fields, line of 100 | 100 types from one declaration in the class; at least 20,000 different types |
| own: adversarial | OA12 | 300 fields, line of 300 | at least 20,000 different types |
| own: adversarial | OA13 | 20 fields, fan of 32 over 50 | 224 types from one declaration in the class; at least 20,000 different types |
| own: adversarial | OA14 | 100 fields, fan of 32 over 100 | 128 types from one declaration in the class; at least 20,000 different types |
| own: adversarial | OA15 | 100 methods, fan of 32 over 100 | 128 types from one declaration in the class; at least 20,000 different types |
| own: total | OT7 | 1700 fields of 3 types | 3400 types from one declaration in the class; 5,100 different types |
| own: total | OT8 | 2500 fields of 3 types | 5000 types from one declaration in the class; 7,500 different types |
| own: total | OT10 | 2600 fields of 2 types | 2600 types from one declaration in the class; 5,200 different types |

False reports in any build: 0. Programs that ended with an error in any build: 0.
