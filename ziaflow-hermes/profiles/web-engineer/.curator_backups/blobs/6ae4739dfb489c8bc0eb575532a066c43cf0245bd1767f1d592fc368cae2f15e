# Retrieval recipes

## Linear

Use the connected GraphQL query tool for project state plus issue details rather than relying on a minimal project-list response. A useful first pass is:

```graphql
query {
  projects(first: 100) {
    nodes { id name state description url }
    pageInfo { hasNextPage endCursor }
  }
  teams { nodes { id key name } }
}
```

Then fetch issues independently to avoid multiplying nested query complexity:

```graphql
query {
  issues(first: 100, orderBy: updatedAt) {
    nodes {
      identifier title description url updatedAt completedAt
      state { name type }
      project { id name }
      assignee { name }
    }
    pageInfo { hasNextPage endCursor }
  }
}
```

Continue each connection with `after` while `hasNextPage` is true. Use introspection before adding uncertain fields. Treat missing project membership as a tracking finding rather than excluding those issues from the review.

## Public GitHub fallback

For a public controlling repository, extract these independent pages together:

- `https://github.com/{owner}/{repo}/pulls`
- `https://github.com/{owner}/{repo}/issues`
- `https://github.com/{owner}/{repo}/pulls?q=is%3Apr+is%3Amerged`
- `https://github.com/{owner}/{repo}/actions`

Read individual recent or consequential pull requests for implementation scope, setup prerequisites, test limitations and deployment-bot evidence. Open-PR lists can be paginated; the visible first page is not a complete inventory. A displayed repository total may be reported as a page-reported total without claiming every item was reviewed.

Do not infer CI success from run duration or the mere presence of a workflow run. Public extraction can omit status icons and dynamic check panels. Obtain an explicit conclusion from a run/check page or qualify the result as unconfirmed. A deployment-bot Ready preview establishes only the reported preview deployment, not full acceptance or production behavior.
