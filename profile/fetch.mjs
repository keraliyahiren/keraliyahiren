
import { mkdir, writeFile } from 'node:fs/promises';

const token = process.env.GITHUB_TOKEN;

if (!token) {
  console.log('GITHUB_TOKEN is not set; skipping live GitHub data fetch.');
  process.exit(0);
}

const username = 'keraliyahiren';

const query = `
  query (
    $login: String!
    $from: DateTime!
    $to: DateTime!
  ) {
    user(login: $login) {
      name
      followers(first: 1) {
        totalCount
      }
      repositories(
        ownerAffiliations: OWNER
        first: 100
        orderBy: { field: UPDATED_AT, direction: DESC }
      ) {
        totalCount
        nodes {
          name
          url
          description
          stargazerCount
          forkCount
          primaryLanguage {
            name
            color
          }
          languages(first: 10, orderBy: { field: SIZE, direction: DESC }) {
            edges {
              size
              node {
                name
              }
            }
          }
        }
      }
      contributionsCollection(
  from: $from
  to: $to
) {
        contributionCalendar {
          totalContributions
          weeks {
            contributionDays {
              date
              contributionCount
              color
            }
          }
        }
        totalCommitContributions
        totalPullRequestContributions
        totalIssueContributions
      }
    }
  }
`;

const year = new Date().getUTCFullYear();
const from = `${year}-01-01T00:00:00Z`;
const to = `${year}-12-31T23:59:59Z`;

console.log(`Fetching GitHub data for ${username}...`);

const response = await fetch('https://api.github.com/graphql', {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json',
    Accept: 'application/vnd.github+json'
  },
  body: JSON.stringify({
    query,
    variables: {
      login: username,
      from,
      to
    }
  })
});

if (!response.ok) {
  const errorText = await response.text();
  throw new Error(
    `GitHub API failed (${response.status}): ${errorText}`
  );
}

const payload = await response.json();

if (payload.errors?.length) {
  throw new Error(
    payload.errors.map(error => error.message).join('; ')
  );
}

const user = payload.data?.user;

if (!user) {
  throw new Error(`GitHub user not found: ${username}`);
}

const repos = user.repositories.nodes;

const stars = repos.reduce(
  (sum, repo) => sum + repo.stargazerCount,
  0
);

// Calculate language distribution
const languages = {};

for (const repo of repos) {
  for (const edge of repo.languages.edges) {
    const language = edge.node.name;

    languages[language] =
      (languages[language] ?? 0) + edge.size;
  }
}

const languageTotal = Object.values(languages).reduce(
  (sum, bytes) => sum + bytes,
  0
);

const languageShares = Object.entries(languages)
  .map(([name, bytes]) => ({
    name,
    bytes,
    percent: languageTotal
      ? (bytes / languageTotal) * 100
      : 0
  }))
  .sort((a, b) => b.bytes - a.bytes);

// Contribution statistics
const contributions = user.contributionsCollection;
const calendar = contributions.contributionCalendar;

const days = calendar.weeks.flatMap(
  week => week.contributionDays
);

let longest = 0;
let run = 0;
let longestStart = null;
let longestEnd = null;
let runStart = null;

for (const day of days) {
  if (day.contributionCount > 0) {
    if (run === 0) {
      runStart = day.date;
    }

    run++;

    if (run > longest) {
      longest = run;
      longestStart = runStart;
      longestEnd = day.date;
    }
  } else {
    run = 0;
  }
}

let current = 0;

for (
  let i = days.length - 1;
  i >= 0 && days[i].contributionCount > 0;
  i--
) {
  current++;
}

// Final data object
const data = {
  fetchedAt: new Date().toISOString(),

  user: {
    login: username,
    name: user.name,
    followers: user.followers.totalCount
  },

  stats: {
    commits: contributions.totalCommitContributions,
    pullRequests: contributions.totalPullRequestContributions,
    issues: contributions.totalIssueContributions,
    stars,
    repositories: user.repositories.totalCount,
    followers: user.followers.totalCount
  },

  contributions: {
    total: calendar.totalContributions,
    currentStreak: current,
    longestStreak: longest,
    longestStreakStart: longestStart,
    longestStreakEnd: longestEnd,
    days
  },

  languages: languageShares,

  repositories: repos.map(repo => ({
    name: repo.name,
    url: repo.url,
    description: repo.description,
    stars: repo.stargazerCount,
    language: repo.primaryLanguage?.name ?? 'Other'
  }))
};

// Save GitHub data
const outputDirectory = new URL('./data/', import.meta.url);

await mkdir(outputDirectory, { recursive: true });

await writeFile(
  new URL('./data/github.json', import.meta.url),
  JSON.stringify(data, null, 2),
  'utf8'
);

console.log('GitHub data fetched successfully!');
console.log(`User: ${username}`);
console.log(`Repositories: ${data.stats.repositories}`);
console.log(`Stars: ${data.stats.stars}`);
console.log(`Followers: ${data.stats.followers}`);
console.log(`Contributions: ${data.contributions.total}`);
console.log('Saved: profile/data/github.json');
