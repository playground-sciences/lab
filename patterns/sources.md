# Patterns: where the text came from

*Draft.*

- The 33,583 descriptions come from two public sources: the O*NET 30.2 Database (U.S. Department of Labor, Employment and Training Administration, used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); O*NET is a trademark of USDOL/ETA) and ESCO v1.2.1, the skills classification of the European Commission. We changed the form of that data (samples, scores, groupings). Neither body has approved or endorsed what we did with it.
- Job posts. About 557 public job posts fed the 1,345 training examples and the 149-example test, beside the O*NET and ESCO items. Most (484) come from one family of roles, so the long-post scores lean on that family. The test holds 94 short items and 55 long posts: 48 from that family, 7 from two smaller sets. The 32 posts across 11 occupations were the separate family check. No post text is in this repo and none will be.
- The answers. The answer key and the training labels were written by a model following the rubric, then checked by code for exact quotes. Nobody hand-labelled them.
- The 149-example test is not published. Its answer list includes one person's private map, so it cannot go out as built.
