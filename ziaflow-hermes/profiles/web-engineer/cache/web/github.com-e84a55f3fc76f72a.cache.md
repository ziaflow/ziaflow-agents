[Skip to content](https://github.com/ziaflow/astro-wind-zf-test/pull/66#start-of-content)

You signed in with another tab or window. [Reload](https://github.com/ziaflow/astro-wind-zf-test/pull/66) to refresh your session.You signed out in another tab or window. [Reload](https://github.com/ziaflow/astro-wind-zf-test/pull/66) to refresh your session.You switched accounts on another tab or window. [Reload](https://github.com/ziaflow/astro-wind-zf-test/pull/66) to refresh your session.Dismiss alert

{{ message }}

## Conversation

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=80&v=4)](https://github.com/ziaflow)

### ![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=48&v=4)**[ziaflow](https://github.com/ziaflow)**     commented   [1 hour agoNov 5, 2026](https://github.com/ziaflow/astro-wind-zf-test/pull/66\#issue-6227505143)•   edited      Loading          \#\#\# Uh oh!        There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/66).


Copy link


Copy Markdown

Owner

## Summary

- Align the active Studio post schema with fields present in the deployed schema: editorialStatus, editorNotes, and targetKeywords.
- Remove the automatic current-time publishedAt value. A publication date is required only when the editor marks a post approved, so saved drafts can remain undated.
- Default new posts to ai\_drafted while allowing older records with no editorial status to remain valid until reviewed.

## Evidence

- Active Studio config: studio-gemini-blog/sanity.config.ts points to project 92p0tpps / production.
- The deployed post schema currently requires publishedAt and editorialStatus. Before metadata cleanup, 10 of 12 current article drafts were invalid: six lacked editorialStatus and four lacked publishedAt. Two were valid. After adding ai\_drafted to the six unclassified draft records, eight of twelve validate and four still fail only because publishedAt is required for drafts.
- Validation reports complete=false for every record, so custom validation checks remain unverified.
- A separate legacy schema registration remains present. This PR updates the active Studio source; it does not deploy or replace either registered schema.

## Safety

- No Sanity schema was deployed and no published document was edited.
- Existing publishedAt values on records were left intact; no dates were invented.
- The Studio deployment and post-deployment validation remain pending merge/release review.

## Validation

- Compared the active Studio source with the deployed schema and validated 12 article drafts through Sanity.
- Vercel preview check passed for the branch; no local Studio build or test command was run.

Sorry, something went wrong.


### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/66).

All reactions

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=40&v=4)](https://github.com/ziaflow)

`
          fix: allow drafts without publication dates
`

Loading

Loading status checks…

### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/66).

`
          13c9673
`

[![@vercel](https://avatars.githubusercontent.com/in/8329?s=80&v=4)](https://github.com/apps/vercel)

### **[vercel](https://github.com/apps/vercel) Bot**     commented   [1 hour agoNov 5, 2026](https://github.com/ziaflow/astro-wind-zf-test/pull/66\#issuecomment-6663647044)•   edited      Loading          \#\#\# Uh oh!        There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/66).


Copy link


Copy Markdown

| The latest updates on your projects. Learn more about [Vercel for GitHub](https://vercel.link/github-learn-more).

| Project | Deployment | Actions | Updated |
| :-- | :-- | :-- | :-- |
| [![](https://camo.githubusercontent.com/e7dc2b41aeb5ff5c3a4266d434c57fe12da0c69ea3f23e551865e4d682d4f562/68747470733a2f2f76657263656c2e636f6d2f6170692f7777772f6176617461723f70726f6a65637449643d70726a5f563032687751764263513934434b5a6c44514d326e62596944424c38267465616d49643d7465616d5f6d56706a435954366a5076464e38756a764d316b624e774226733d3332)](https://vercel.com/jeremys224-4312s-projects/astro-wind-zf-test)[astro-wind-zf-test](https://vercel.com/jeremys224-4312s-projects/astro-wind-zf-test) | ![Ready](https://camo.githubusercontent.com/2d058aa4937109084c3b00dc259081ef9f01257a8504a292a286041635575d96/68747470733a2f2f76657263656c2e636f6d2f7374617469632f7374617475732f72656164792e737667)[Ready](https://vercel.com/jeremys224-4312s-projects/astro-wind-zf-test/3jTarvGUeQ5AL5ZQwKST5RjVA5to) | [Preview](https://astro-wind-zf-test-git-fix-san-823bf1-jeremys224-4312s-projects.vercel.app/) | 1 hour agoNov 5, 2026 4:44pm UTC | |

All reactions

Sorry, something went wrong.


### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/66).

[![@vercel](https://avatars.githubusercontent.com/in/8329?s=40&v=4)](https://github.com/apps/vercel)

[vercel](https://github.com/apps/vercel) Bot [deployed](https://astro-wind-zf-test-f7ari9v6l-jeremys224-4312s-projects.vercel.app/ "Deployment has completed")
to
[Preview](https://astro-wind-zf-test-f7ari9v6l-jeremys224-4312s-projects.vercel.app/) [1 hour agoNovember 5, 2026 16:44](https://github.com/ziaflow/astro-wind-zf-test/pull/66#event-35264190404)

[View deployment](https://astro-wind-zf-test-f7ari9v6l-jeremys224-4312s-projects.vercel.app/)

Hide environmentsShow environments

### This branch was successfully deployed

1 active
deployment


Preview—`13c96730` [Deployed](https://astro-wind-zf-test-f7ari9v6l-jeremys224-4312s-projects.vercel.app/) 1 hour agoNov 5, 2026 by

[vercel\[bot\]](https://github.com/apps/vercel)

[View deployment](https://astro-wind-zf-test-f7ari9v6l-jeremys224-4312s-projects.vercel.app/)

This file contains hidden or bidirectional Unicode text that may be interpreted or compiled differently than what appears below. To review, open the file in an editor that reveals hidden Unicode characters.
[Learn more about bidirectional Unicode characters](https://github.co/hiddenchars)

[Show hidden characters](https://github.com/ziaflow/astro-wind-zf-test/pull/66)

[Sign up for free](https://github.com/join?source=comment-repo) **to join this conversation on GitHub**.
Already have an account?
[Sign in to comment](https://github.com/login?return_to=https%3A%2F%2Fgithub.com%2Fziaflow%2Fastro-wind-zf-test%2Fpull%2F66)

### Reviewers

No reviews

### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/66).

### Assignees

No one assigned

### Labels

None yet

### Projects

None yet

### Milestone

No milestone

### Development

Successfully merging this pull request may close these issues.

None yet

### 1 participant

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=52&v=4)](https://github.com/ziaflow)

Add this suggestion to a batch that can be applied as a single commit.This suggestion is invalid because no changes were made to the code.Suggestions cannot be applied while the pull request is closed.Suggestions cannot be applied while viewing a subset of changes.Only one suggestion per line can be applied in a batch.Add this suggestion to a batch that can be applied as a single commit.Applying suggestions on deleted lines is not supported.You must change the existing code in this line in order to create a valid suggestion.Outdated suggestions cannot be applied.This suggestion has been applied or marked resolved.Suggestions cannot be applied from pending reviews.Suggestions cannot be applied on multi-line comments.Suggestions cannot be applied while the pull request is queued to merge.Suggestion cannot be applied right now. Please check back later.

You can’t perform that action at this time.