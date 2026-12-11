# Patterns: where the text came from

*Draft.*

- The 33,583 descriptions come from two public sources. This page includes information from the [O*NET 30.2 Database](https://www.onetcenter.org/database.html) by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. O*NET® is a trademark of USDOL/ETA. Playground Sciences has modified all or some of this information. USDOL/ETA has not approved, endorsed, or tested these modifications. This service uses the [ESCO classification](https://esco.ec.europa.eu/) of the European Commission (v1.2.1), in a modified form. What we changed in both: we took samples and added scores and groupings.
- Job posts. About 557 public job posts fed the 1,345 training examples and the 149-example test, beside the O*NET and ESCO items. Most (484) come from one family of roles, so the long-post scores lean on that family. The test holds 94 short items and 55 long posts: 48 from that family, 7 from two smaller sets. The 32 posts across 11 occupations were first used for the family check. No post text is in this repo and none will be.
- The answers. The answer key and the training labels were written by a model following the rubric, then checked by code for exact quotes. Nobody hand-labelled them.
- The 149-example test is not published. Its answer list includes one person's private map, so it cannot go out as built.
