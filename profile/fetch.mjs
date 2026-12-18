import { mkdir, writeFile } from 'node:fs/promises';

const token = process.env.GITHUB_TOKEN;
if (!token) {
  console.log('GITHUB_TOKEN is not set; skipping live GitHub data fetch.');
  process.exit(0);
}

const username = 'keraliyahiren';
const query = `query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){ name followers(first: 1) {
  totalCount
} repositories(ownerAffiliations:OWNER,first:100,orderBy:{field:UPDATED_AT,direction:DESC}){totalCount nodes{name url description stargazerCount forkCount primaryLanguage{name color} languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}} } } contributionsCollection(from:$from,to:$to,includePrivateContributions:false){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount color}}} totalCommitContributions totalPullRequestContributions totalIssueContributions} } }`;
const year = new Date().getUTCFullYear();
const from = `${year}-01-01T00:00:00Z`;
const to = `${year}-12-31T23:59:59Z`;
const response = await fetch('https://api.github.com/graphql', {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
  body: JSON.stringify({ query, variables: { login: username, from, to } })
});
const responseText = await response.text();

let payload;

try {
  payload = JSON.parse(responseText);
} catch {
  throw new Error(
    `GitHub GraphQL returned invalid JSON: ${responseText}`
  );
}

if (!response.ok) {
  throw new Error(
    `GitHub GraphQL failed: ${response.status} ${JSON.stringify(payload)}`
  );
}
<<<<<<< HEAD
=======
const payload = await response.json();
>>>>>>> f8d26f3a7f49db7319f332fc8353989ae46aeaa6
if (payload.errors?.length) throw new Error(payload.errors.map(e => e.message).join('; '));
const user = payload.data?.user;
if (!user) throw new Error(`GitHub user not found: ${username}`);

const repos = user.repositories.nodes;
const stars = repos.reduce((sum, repo) => sum + repo.stargazerCount, 0);
const languages = {};
for (const repo of repos) for (const edge of repo.languages.edges) languages[edge.node.name] = (languages[edge.node.name] ?? 0) + edge.size;
const languageTotal = Object.values(languages).reduce((a,b)=>a+b,0);
const languageShares = Object.entries(languages).map(([name,bytes])=>({name,bytes,percent:languageTotal ? bytes/languageTotal*100 : 0})).sort((a,b)=>b.bytes-a.bytes);
const commits = user.contributionsCollection.totalCommitContributions;
const days = user.contributionsCollection.contributionCalendar.weeks.flatMap(w => w.contributionDays);
let longest=0, current=0, run=0, longestStart=null, longestEnd=null, runStart=null;
for (const d of days) {
  if (d.contributionCount > 0) {
    if (run===0) runStart=d.date;
    run++;
    if (run>longest) {longest=run;longestStart=runStart;longestEnd=d.date;}
  } else run=0;
}
for (let i=days.length-1;i>=0 && days[i].contributionCount>0;i--) current++;
const data = {
  fetchedAt: new Date().toISOString(),
  user: { login: username, name: user.name, followers: user.followers.totalCount },
  stats: {
    commits,
    pullRequests: user.contributionsCollection.totalPullRequestContributions,
    issues: user.contributionsCollection.totalIssueContributions,
    stars,
    repositories: user.repositories.totalCount,
    followers: user.followers.totalCount
  },
  contributions: {
    total: user.contributionsCollection.contributionCalendar.totalContributions,
    currentStreak: current,
    longestStreak: longest,
    longestStreakStart: longestStart,
    longestStreakEnd: longestEnd,
    days
  },
  languages: languageShares,
  repositories: repos.map(r=>({name:r.name,url:r.url,description:r.description,stars:r.stargazerCount,language:r.primaryLanguage?.name ?? 'Other'}))
};
await mkdir(new URL('./data/', import.meta.url), {recursive:true});
await writeFile(new URL('./data/github.json', import.meta.url), JSON.stringify(data,null,2));
console.log(`Saved public GitHub data for ${username} (${data.stats.repositories} repositories).`);
