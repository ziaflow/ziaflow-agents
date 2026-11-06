[Skip to content](https://github.com/ziaflow/astro-wind-zf-test/pull/63#start-of-content)

You signed in with another tab or window. [Reload](https://github.com/ziaflow/astro-wind-zf-test/pull/63) to refresh your session.You signed out in another tab or window. [Reload](https://github.com/ziaflow/astro-wind-zf-test/pull/63) to refresh your session.You switched accounts on another tab or window. [Reload](https://github.com/ziaflow/astro-wind-zf-test/pull/63) to refresh your session.Dismiss alert

{{ message }}

## Conversation

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=80&v=4)](https://github.com/ziaflow)

### ![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=48&v=4)**[ziaflow](https://github.com/ziaflow)**     commented   [15 hours agoNov 5, 2026](https://github.com/ziaflow/astro-wind-zf-test/pull/63\#issue-6215180917)


Copy link


Copy Markdown

Owner

## Summary

- Add a signed Sanity webhook endpoint that only syncs published `post` documents.
- Create or update a Superhuman Docs page through the Docs REST API and store the Sanity-document-to-page mapping in Supabase.
- Add HMAC signature and Markdown helper tests, a Supabase setup SQL script, environment-variable examples, and an operator setup guide.

## Setup required before enabling

1. Run `supabase/sanity-docs-sync-setup.sql` manually in the target Supabase project.
2. Set `SANITY_DOCS_WEBHOOK_SECRET`, `SUPERHUMAN_DOCS_API_TOKEN`, `SUPERHUMAN_DOCS_DOC_ID`, and optionally `SUPERHUMAN_DOCS_PARENT_PAGE_ID` as server-side Vercel environment variables. Existing `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` are also required.
3. Configure a Sanity create/update webhook with the filter and projection documented in `docs/integrations/sanity-superhuman-docs-sync.md`.
4. Verify in a preview environment and a non-production Docs document before enabling production sync.

## Validation

- Added `npm run test:sanity-docs` with signature verification and Markdown helper tests.
- Reviewed the handler against the repository’s Sanity post schema and `/posts/[slug]` route.
- Tests and Astro build were not run here because the connected GitHub tools do not provide a code execution environment.

## Safety / limitations

- No hosted database, Sanity webhook, Vercel environment variable, or production deployment was changed.
- Only published posts are synced; delete/unpublish events do not delete Docs pages.
- Portable Text is projected to plain text in this first version.
- Docs page writes are asynchronous; confirm the resulting page in the destination document. See the setup guide for the page-creation retry caveat and static-site build requirement.

Sorry, something went wrong.


### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).

All reactions

[ziaflow](https://github.com/ziaflow)


added 2 commits
[15 hours agoNovember 4, 2026 18:54](https://github.com/ziaflow/astro-wind-zf-test/pull/63#commits-pushed-cfb4247)

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=40&v=4)](https://github.com/ziaflow)

`
          Add signed Sanity to Superhuman Docs sync
`

Loading

Loading status checks…

### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).

`
          cfb4247
`

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=40&v=4)](https://github.com/ziaflow)

`
          Harden Sanity Docs sync mapping and canonical links
`

Loading

Loading status checks…

### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).

`
          7834304
`

[![@vercel](https://avatars.githubusercontent.com/in/8329?s=80&v=4)](https://github.com/apps/vercel)

### **[vercel](https://github.com/apps/vercel) Bot**     commented   [15 hours agoNov 5, 2026](https://github.com/ziaflow/astro-wind-zf-test/pull/63\#issuecomment-6647590511)•   edited      Loading          \#\#\# Uh oh!        There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).


Copy link


Copy Markdown

| The latest updates on your projects. Learn more about [Vercel for GitHub](https://vercel.link/github-learn-more).

| Project | Deployment | Actions | Updated |
| :-- | :-- | :-- | :-- |
| [![](https://camo.githubusercontent.com/e7dc2b41aeb5ff5c3a4266d434c57fe12da0c69ea3f23e551865e4d682d4f562/68747470733a2f2f76657263656c2e636f6d2f6170692f7777772f6176617461723f70726f6a65637449643d70726a5f563032687751764263513934434b5a6c44514d326e62596944424c38267465616d49643d7465616d5f6d56706a435954366a5076464e38756a764d316b624e774226733d3332)](https://vercel.com/jeremys224-4312s-projects/astro-wind-zf-test)[astro-wind-zf-test](https://vercel.com/jeremys224-4312s-projects/astro-wind-zf-test) | ![Ready](https://camo.githubusercontent.com/2d058aa4937109084c3b00dc259081ef9f01257a8504a292a286041635575d96/68747470733a2f2f76657263656c2e636f6d2f7374617469632f7374617475732f72656164792e737667)[Ready](https://vercel.com/jeremys224-4312s-projects/astro-wind-zf-test/7LRDNhNe5T5GT2LQGMKwVxUeoQ3o) | [Preview](https://astro-wind-zf-test-git-feat-sa-cf64ef-jeremys224-4312s-projects.vercel.app/) | 1 hour agoNov 5, 2026 4:42pm UTC | |

All reactions

Sorry, something went wrong.


### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).

[![@ziaflow](https://avatars.githubusercontent.com/u/194859865?s=40&v=4)](https://github.com/ziaflow)

`
          fix: restore Astro runtime dependencies
`

Loading

Loading status checks…

### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).

`
          09ff240
`

[![@vercel](https://avatars.githubusercontent.com/in/8329?s=40&v=4)](https://github.com/apps/vercel)

[vercel](https://github.com/apps/vercel) Bot [deployed](https://astro-wind-zf-test-g0shsr0oo-jeremys224-4312s-projects.vercel.app/ "Deployment has completed")
to
[Preview](https://astro-wind-zf-test-g0shsr0oo-jeremys224-4312s-projects.vercel.app/) [1 hour agoNovember 5, 2026 16:42](https://github.com/ziaflow/astro-wind-zf-test/pull/63#event-35264048505)

[View deployment](https://astro-wind-zf-test-g0shsr0oo-jeremys224-4312s-projects.vercel.app/)

Hide environmentsShow environments

### This branch was successfully deployed

1 active
deployment


Preview—`09ff2400` [Deployed](https://astro-wind-zf-test-g0shsr0oo-jeremys224-4312s-projects.vercel.app/) 1 hour agoNov 5, 2026 by

[vercel\[bot\]](https://github.com/apps/vercel)

[View deployment](https://astro-wind-zf-test-g0shsr0oo-jeremys224-4312s-projects.vercel.app/)

This file contains hidden or bidirectional Unicode text that may be interpreted or compiled differently than what appears below. To review, open the file in an editor that reveals hidden Unicode characters.
[Learn more about bidirectional Unicode characters](https://github.co/hiddenchars)

[Show hidden characters](https://github.com/ziaflow/astro-wind-zf-test/pull/63)

[Sign up for free](https://github.com/join?source=comment-repo) **to join this conversation on GitHub**.
Already have an account?
[Sign in to comment](https://github.com/login?return_to=https%3A%2F%2Fgithub.com%2Fziaflow%2Fastro-wind-zf-test%2Fpull%2F63)

### Reviewers

No reviews

### Uh oh!

There was an error while loading. [Please reload this page](https://github.com/ziaflow/astro-wind-zf-test/pull/63).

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