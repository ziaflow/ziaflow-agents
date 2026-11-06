# Blog Post Scheduling using Sanity

Enable the ability to schedule blog posts in Sanity Studio and have them only appear on the ZiaFlow website once the scheduled `publishedAt` date has passed.

## User Review Required

> [!IMPORTANT] > **Static Rebuilds Required**: Since ZiaFlow is a static site (using `output: 'static'`), content is only updated during the build process. To make scheduling work perfectly, you must ensure your site rebuilds when a post's scheduled time arrives.
>
> We recommend:
>
> 1.  **Sanity Webhooks**: To trigger a build whenever you publish a post.
> 2.  **Scheduled Builds**: Using a CRON job (e.g., in GitHub Actions or Netlify) to rebuild the site once a day or every few hours to "release" future-dated posts.

## Proposed Changes

### Blog Frontend

#### [MODIFY] [index.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/posts/index.astro)

Update the `POSTS_QUERY` to filter by date.

```javascript
const POSTS_QUERY = `*[
  _type == "post"
  && defined(slug.current)
  && publishedAt <= now()
]|order(publishedAt desc){_id, title, slug, publishedAt, mainImage}`;
```

#### [MODIFY] [[slug].astro](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/posts/[slug].astro)

Update both `getStaticPaths` and the individual post query to respect the publication date.

```javascript
// getStaticPaths
const SLUGS_QUERY = `*[_type == "post" && defined(slug.current) && publishedAt <= now()]{
  "params": {"slug": slug.current}
}`;

// Single post query
const POST_QUERY = `*[_type == "post" && slug.current == $slug && publishedAt <= now()][0]`;
```

## Verification Plan

### Manual Verification

1.  **Direct Check**: Create a post in Sanity Studio with a `publishedAt` date set to tomorrow.
2.  **Verify Absence**: Run a local build or check the dev server (if filtering is enabled for dev) to ensure the post does NOT appear.
3.  **Verify Presence**: Change the date to yesterday and ensure it DOES appear.
