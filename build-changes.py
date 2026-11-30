#!/usr/bin/env python3
"""Build the archive banner pages and the change log for /fairness-ticket/.
Run from this folder after editing index.html:  python3 build-changes.py
To add a version: copy the outgoing index.html to vN/index.html first, add an entry to VERSIONS and NOTES."""
import difflib, html, re, pathlib
from html.parser import HTMLParser
HERE = pathlib.Path(__file__).parent
BASE = 'https://meow-meow.io/fairness-ticket/'
REPO = 'https://github.com/0xmeowmeow/fairness-ticket'
# oldest first; the last one is the current page
VERSIONS = [
    ('1', 'v1/index.html', '29 November 2026', 'First published version.'),
    ('2', 'v2/index.html', '29 November 2026', 'Rescored against a wider evidence file. Adds a sixth dimension and the AI\'s own account.'),
    ('3', 'v3/index.html', '29 November 2026', 'Adds the two new laws, how criticism is handled, and what the Greens already knew about Steele-John.'),
    ('4', 'v4/index.html', '29 November 2026', 'States the finding that no party passes every time. Opens the page to submissions.'),
    ('5', 'v5/index.html', '29 November 2026', 'States the one outcome the page is after. Adds the case for modelling both sides of an attack, and a caveat on the AI\'s own calibration.'),
    ('6', 'v6/index.html', '30 November 2026', 'Sets out what is and is not supported about where the letter against Steele-John came from.'),
    ('7', 'v7/index.html', '30 November 2026', 'Withdraws a suggested link between the letter and the leadership ballot. Moves the affair to its own page.'),
    ('8', 'v8/index.html', '30 November 2026', 'Narrows the site to the ranking and the case for an office for men. Side pages are archived.'),
    ('9', 'v9/index.html', '30 November 2026', 'Says who the argument includes: trans men and trans women.'),
    ('10', 'v10/index.html', '30 November 2026', 'Opens with the one point, the evidence for it and the one ask. Everything that does not address the point is archived.'),
    ('11', 'v11/index.html', '30 November 2026', 'Names the pattern the evidence shows, gamma bias, and makes removing it the job of the office for men.'),
    ('12', 'v12/index.html', '30 November 2026', 'Removes party from the page. People are grouped in lettered blocks by a count of recorded acts.'),
    ('13', 'v13/index.html', '30 November 2026', 'Every act now links to a source. One act was wrongly attributed and is removed; one had no published source and is removed.'),
    ('14', 'v14/index.html', '30 November 2026', 'Lists by name every member of Parliament with nothing counted, under a title the author chose.'),
    ('15', 'v15/index.html', '30 November 2026', 'Adds one act: a senator standing at a media conference beside a writer who has said "kill all men".'),
    ('16', 'v16/index.html', '30 November 2026', 'Adds a disclaimer to the method: the page is not correct, takes a side, and is open to challenge.'),
    ('17', 'v17/index.html', '30 November 2026', 'States that choosing legal action over the open challenge process will be counted as an act.'),
    ('18', 'v18/index.html', '30 November 2026', 'A claim nobody has sent a correction for is treated as unchallenged. Adds a one-page record of what was done to be fair.'),
    ('19', 'v19/index.html', '30 November 2026', 'Restores one act on the author\'s own first-hand account, marked as his and on his responsibility.'),
    ('20', 'v20/index.html', '30 November 2026', 'Adds a count of what eleven of the thirteen people posted on Facebook, and one act for each who marked International Men\'s Day.'),
    ('21', 'v21/index.html', '30 November 2026', 'The envoy\'s absence now rests on his own published words, not the author\'s account.'),
    ('22', 'v22/index.html', '30 November 2026', 'Sets a start date: only acts on or after 15 October 2026 are counted.'),
    ('23', 'v23/index.html', '30 November 2026', 'Shows the acts from before the start date, marked as not counted.'),
    ('24', 'v24/index.html', '30 November 2026', 'Adds data from the Parliament\'s own record of speeches: a grid for each person, and ten new acts.'),
    ('25', 'v25/index.html', '30 November 2026', 'States a rule: speaking about one sex without mentioning the other is not counted against anyone.'),
    ('26', 'v26/index.html', '30 November 2026', 'Adds one act: the men\'s health envoy replying that he is working on an office for men.'),
    ('27', 'v27/index.html', '30 November 2026', 'Adds a page that tracks open questions, starting with whether the government is working on an office for men.'),
    ('28', 'v28/index.html', '30 November 2026', 'A new opening that says what the page is, adopted from a reader\'s criticism. The first decision is posted.'),
    ('29', 'index.html', '30 November 2026', 'Restores the author\'s own opening. Keeps the button for sending a correction.'),
]
NOTES = {
 '29': [
  ('The opening from version 27 is restored: "One point. One count. One ask."', 'The author did not like the reader\'s opening once it was up. He said the page had continuity and he could see his thought process in it, and that the break meant it was no longer his.'),
  ('Kept from version 28: the button for sending a correction, and the shorter row of links.', 'That part of the criticism stands. The decision is updated on the decisions page.'),
  ('Added under the opening: a link to the step-by-step record of how the page got here, in the author\'s words and the AI\'s.', 'So the thinking behind the page can be followed from the top.'),
 ],
 '28': [
  ('New opening: a title that says what the page is, then "What this is", "Why a ruler" and "How to read it", in the first person.', 'A reader\'s criticism, accepted by the author. Listed on the decisions page as the first decision.'),
  ('A button at the top for sending a correction, and a shorter row of links.', 'The same reader could not find where to send feedback.'),
  ('Not taken up from the reader\'s draft: lines about scores and weights that no longer exist, and one sentence the author had not confirmed as his own.', 'The reader was working from version 9.'),
  ('The opening is in the first person. The rest of the page still says "the author".', 'Not yet converted.'),
 ],
 '27': [
  ('New page: "Being tracked". Its first entry sets the envoy\'s reply, "yes. Working on that", beside what a senior minister said earlier in the year, and lists what would confirm it and what would contradict it.', 'The author does not believe the reply and asked for it to be tracked. The act stays counted, because it records what was said. Whether it is true is a separate question and now has its own page.'),
 ],
 '26': [
  ('New act for Dan Repacholi, +1: asked under his own post whether there will ever be an office for men and whether he could push for one, he replied "yes. Working on that". His number goes from +2 to +3.', 'Found in the same comment thread as his reply about Parliament not sitting, while testing ways to read reactions on comments. It bears directly on the one ask this page makes.'),
 ],
 '25': [
  ('Added to the method: a speech or post about women\'s experience that does not mention men is not counted against the person, and the same holds for one about men that does not mention women.', 'The author confirmed the AI\'s decision not to count such a speech, and said he hopes the same room is given when people speak about male victims. No number changed.'),
 ],
 '24': [
  ('New page: "What they said in Parliament". Every speech in either house from 15 October to 30 November 2026 that uses one of 24 phrases, with its speaker, date and a link to the official record.', 'The author asked for a way to get more data. The Parliament\'s speech search covers every member, needs no login, and gives a permanent link to each speech.'),
  ('Each person in the blocks now has a grid: how many of their speeches used phrases about women and about men in four situations.', 'The author\'s point: a number on its own needs something beside it to show what it means. The four situations are those of the gamma bias matrix.'),
  ('Ten new acts, each from a speech read in full. Counted for: Repacholi (two), O\'Brien, Holzberger, Roberts, Willcox, Coffey and Teesdale. Counted against: McKim and Husic.', 'Six people who were on the list of members with nothing counted now have a number. The two acts counted against use the standard the page already applied to ministers: men named only as the source of violence, or addressed as a class.'),
  ('Not counted: a speech that named only women killed and did not mention men at all.', 'The page\'s existing standard is about leaving out a figure for men from a source that has one. The speech cited a count that covers women only, so the standard does not reach it.'),
 ],
 '23': [
  ('New section: "Before the start date", listing the thirteen earlier acts with their sources, each marked as not counted.', 'The author\'s decision: what was removed may still matter and can be shown, but the page has to follow its own rule, so none of it is counted.'),
 ],
 '22': [
  ('Only acts on or after 15 October 2026 are counted. That is the day the allegations against Senator Steele-John became public.', 'The author\'s decision, to bound the page in a way people can understand. He accepted in advance that it would remove acts he had asked for.'),
  ('No longer counted, because they happened before the start date: the media conference of 8 April 2026; the Prime Minister\'s speech of February 2024; the estimates answer of February 2026; the three acts recorded for Pauline Hanson; the shadow envoy appointment of May 2026; the envoy\'s role, the platform change and the young men\'s group.', 'The same rule applied to every act, whichever way it counted.'),
  ('Four people leave the blocks because all their counted acts were before the start date: Anthony Albanese, Pauline Hanson, David Pocock and Penny Wong. They move to the list of members with nothing counted.', 'A consequence of the start date.'),
  ('Whitten\'s act now quotes his speech of 17 November 2026 from the Senate\'s own record.', 'The earlier wording, "five times in 2026", covered speeches before the start date.'),
 ],
 '21': [
  ('The act against Dan Repacholi now quotes his own reply, "no. Parliament isn\'t sitting.", and links to the post it sits under. His number is unchanged.', 'The reply was found in the comments under his own post of 18 November 2026. The author had said it was there.'),
  ('Removed: the section "The author\'s own account", and the exception in the method that allowed an act on the author\'s word.', 'No act needs it now. Every act on the page again links to a published source.'),
  ('The person who asked the question is not named.', 'They are a member of the public.'),
 ],
 '20': [
  ('New page: "What they posted", a count of recent Facebook posts by eleven of the thirteen people, sorted by a stated rule, with each post quoted and linked.', 'The author\'s instruction: read the politicians\' own public posts, pick anything that fits a stated rule, and say how it was counted. A politician\'s own page is treated as a source.'),
  ('New act, +1, for four people: posting publicly to mark International Men\'s Day 2026. Applied to everyone who did it: Repacholi, Bell, O\'Brien and Kearney.', 'One mechanical rule applied the same way to all, whichever block they were in. No other post was turned into an act; the rest are shown as counts and quotes for the reader to weigh.'),
  ('Steele-John\'s three acts now link to his own statement in place of a news report of it.', 'The statement was found on his page, and his own words are the stronger source.'),
  ('Two pages could not be found and are not in the count of posts: Whitten\'s and Pocock\'s.', 'The addresses tried did not exist.'),
 ],
 '19': [
  ('Restored against Dan Repacholi: not attending the action to end male suicide. His number goes from +2 back to +1.', 'The author witnessed it. His position: it is his page and his liability, so he is the one person who can put his own account on it, qualified and published as his. Nobody else\'s unsourced account is accepted.'),
  ('The act is marked as resting on the author\'s account, and links to a statement of that on the page.', 'So that a reader can see it is different in kind from every other act.'),
 ],
 '18': [
  ('Added to the disclaimer: a claim that nobody has sent a correction for is not considered challenged.', 'The author\'s rule.'),
  ('New page linked from the disclaimer: "What was done to be fair", a single printable record.', 'The author asked for one piece of paper showing every effort made to be fair to people with far more power than he has. It also lists what has not been done.'),
 ],
 '17': [
  ('Added to the disclaimer: using legal action to silence the page, in place of the challenge process, is counted as an act against the point.', 'The author\'s rule. His reasoning: silencing criticism is a deliberate act, and rejecting an open mechanism for critique in favour of litigation works against the objective.'),
 ],
 '16': [
  ('New disclaimer under "How the number is built".', 'The author\'s wording, at his request: the page is not correct, it is the best that can be done with published information, it takes a biased stance, it never aimed to be neutral, and it does not aim to misrepresent anyone.'),
 ],
 '15': [
  ('New act against David Shoebridge: on 8 April 2026 he stood at a media conference beside a writer who has said, in her own words, that she tweeted "kill all men". His number goes from −1 to −2.', 'The author asked for it to be counted as an act. Two sources: a report of the media conference, and her own words in a 2016 interview.'),
  ('A line under that act says no federal politician was found to have criticised it.', 'The author asked whether silence could be counted. The AI advised against scoring individuals for silence, because silence has no source, and suggested stating what was found instead. One search was made.'),
  ('Not restored: the envoy\'s absence from the action to end male suicide.', 'The author said it was reported in a Facebook post. The AI read the posts on the envoy\'s public page and did not find it. Correction, made later the same day: the AI also said it had read the comments under his four Men\'s Day posts. It had not. The reader had captured comments from a different page, and the AI reported the result without checking what it had captured.'),
 ],
 '14': [
  ('New section: "Blind, Avoidant, Inactive, or Ignorant", listing every current member of both houses who has no act counted.', 'The author\'s decision and the author\'s title. His reasoning: the count concedes as much as it can, since any single act of any size gives a person a number, so those with none can be named as a group and the name can be a judgment.'),
  ('The title carries a link asking "Are we wrong? Tell us here".', 'The author\'s wording. He holds that he is not required to search each member\'s record, because the submission form exists for that.'),
 ],
 '13': [
  ('Every act in the count now carries a link to a source. The build fails if one does not.', 'The author\'s instruction: every act is linked to a source.'),
  ('Removed from Ged Kearney: "Has said courage, strength, leadership and protection are valuable." Her number goes from 0 to −1.', 'The AI\'s error. The words were spoken by the head of a charity at a media event she attended on 6 May 2026, not by her. Every version from 3 to 12 carried the wrong attribution.'),
  ('Removed from Dan Repacholi: not attending the action to end male suicide. His number goes from +1 to +2.', 'It was reported first-hand by the author and no published account exists to link to.'),
  ('Reworded: Nick McKim\'s act, Sean Bell\'s act, and the description of the young men\'s group.', 'Each now uses the words in its source. McKim said the investigation would ensure procedural fairness "for everyone"; earlier versions said he asked for it for Steele-John.'),
  ('The Prime Minister\'s statement is dated: 7 February 2024.', 'Found in the official transcript.'),
 ],
 '12': [
  ('Party names, party colours, the party score table and the party-by-party evidence are removed.', 'The author\'s decision: party is what drives the tribal reading of the page and has no bearing on the point.'),
  ('The score out of 10 on six dimensions is replaced by a count: +1 for each kind of recorded act toward the point, −1 for each away from it. People with the same number share a lettered block.', 'Proposed by the AI when party scores had nothing left to stand on. The author accepted it as fair to the purpose while saying it strips nuance that matters to him.'),
  ('Only people with something on the record about the point are listed. The rows for "all other" members, and people credited only for votes on other matters, are gone.', 'The author\'s rule. He holds that not commenting is not neutral, and chose to leave those people out instead of counting it against them.'),
  ('Removed: the sections on how criticism is handled, the two new laws, and how the ranking turns into a voting preference.', 'They do not address the point directly.'),
  ('Four people who previously carried only a party score now have a number of their own: Albanese, Kearney, Plibersek and Wong.', 'Each rests on a statement already cited on earlier versions.'),
  ('The page for changing weights and scores is archived with version 11\'s data.', 'It was built on the six dimensions and the party table, which no longer exist.'),
 ],
 '11': [
  ('New page linked from the ask: "The bias, and the job", on gamma bias.', 'The author found the term and judged it directly relevant: it is both the reason for an office for men and its job. No score changed.'),
  ('The page uses gamma bias as a name for a pattern and measures the pattern from official sources. It does not use the theory as evidence.', 'The AI checked the theory\'s standing: a 2019 book chapter, criticised in print, with no independent test found. The page says so.'),
 ],
 '10': [
  ('New opening section: the point, the evidence and the ask.', 'The author asked for a single point, backed by evidence, with one suggested ask as the solution. No score changed.'),
  ('Archived: the page on the exchange between two senators, and ten of the questions on the questions page.', 'The author judged that the site had drifted, and that anything not addressing the point directly should go. Archived pages stay readable and are no longer linked.'),
  ('New rule on the submission form: a submission that does not address the point is declined as not relevant.', 'The author\'s rule, which he says binds him as well.'),
  ('Corrected: version 9 was dated 1 December 2026. It was published on 30 November 2026.', 'The AI\'s dating error.'),
 ],
 '9': [
  ('Added under "What this page is after": a statement that trans men and trans women both need support and are at least partly under this argument\'s umbrella.', 'The author\'s own statement, added at his request. No score changed.'),
  ('Added to the same section: intersex people need representation; whether trans and intersex people want their own office or a place in this one is theirs to decide.', 'The author\'s own statement. He will support those fights where warranted and does not claim to lead them.'),
 ],
 '8': [
  ('Archived: the page of the author\'s positions on other questions. It stays at meow-meow.io/fairness-ticket/positions/ and is no longer linked from current pages or open to challenge.', 'The author\'s decision, to keep the argument on the ranking and the case for an office for men. Each of those entries is a separate debate.'),
  ('Archived: the commentary on the Steele-John affair, now at meow-meow.io/fairness-ticket/steele-john/commentary/. The Steele-John page keeps the timeline, the claims with their levels of support, what was looked for and not found, and his own statement.', 'The facts support his place in the ranking. The commentary is the author\'s judgment and is a separate debate.'),
  ('Kept: the page on the exchange between two senators.', 'The author judged it necessary, because it is the explanation he is most often asked for.'),
  ('Links to the archived pages removed from the ranking and the questions page.', 'So that the pages in current use point only at the argument being made.'),
 ],
 '7': [
  ('Taken down by the author: the page reading one comment thread closely, and the entry on consent, domestic violence and suicide under other questions.', 'The author\'s decision. Both are kept privately.'),
  ('Withdrawn: the row that listed a link between the letter and the party\'s leadership ballot as "circumstantial", and the rows that existed only to support it.', 'The author set the test himself: if the source of the suggestion could not be found, the claim would not be made, even as circumstantial. The AI checked published reports and looked for the commentary the author remembered reading. What it found argues that women\'s safety was being used for political ends. It does not mention the leadership ballot.'),
  ('Recorded in the AI\'s account on the ranking: how it described the party\'s file on Steele-John, and how it treated the author\'s judgment of the leader.', 'The author asked for it to be recorded. The AI had taken a newspaper\'s description of the file as a secret dossier for managing the media, when the man it concerned and the party\'s own finding described a record made in his support. It also answered the author\'s moral judgment of the leader as if it were a factual claim needing proof.'),
  ('Removed from the positions page and the Steele-John page: the writer\'s defence of "kill all men" and the softening placed around it.', 'The AI had written in her defence ("stated fairly"), that it was not a crime, that she apologised, and that the politicians beside her were there for another cause. Each is a version of a defence the AI had made in earlier conversations with the author and withdrawn, and it had read that record the day before. The author pointed it out. One standard: a call to kill any group is indefensible.'),
  ('New page for the whole Steele-John affair: a timeline, each claim with its level of support, and what was looked for and not found.', 'Requested by the author.'),
 ],
 '6': [
  ('New table in the Steele-John entry: nine claims about where the letter came from, each with its level of support.', 'The author asked for a suggestion he had heard, that the letter followed from the leadership ballot, to be stated at exactly the level of support each part is owed. No score changed.'),
  ('Added after the table: what the affair would show if Steele-John\'s account is right.', 'The author\'s point: gender can be used as an attack by people with power against others with power. Stated conditionally, because the account is not established.'),
  ('The table names no one as responsible for the letter.', 'The AI searched and found no source connecting the letter to any candidate in the ballot. The author\'s instruction was not to overstate by the smallest amount, and the page\'s own rule is that an allegation needs direct knowledge.'),
 ],
 '5': [
  ('New section: "What this page is after".', 'The author holds one outcome and no platform, and said so. An earlier draft by the AI listed six positions; the author corrected it. The AI then named the outcome as an office for men; the author corrected that too. The outcome is equality between men and women, and the office, standing next to the Office for Women, is the means.'),
  ('New passage: "Preventing an attack means modelling it", with a study of two-way violence.', 'The author\'s argument: preventing harm to women needs a model of the attack, including what is not currently measured. The AI found and checked the study.'),
  ('New page: "Questions people ask", including what radical centrism is and the author having once stood against Barnaby Joyce.', 'Requested by the author. Most people do not understand the position, and someone had pointed out the Joyce coincidence.'),
  ('New page: "How the author reasons about other things", starting with whether One Nation is a racist party.', 'Requested by the author, so that readers can see how positions are reached and challenged. The first entry includes the AI\'s correction of the author, which he asked for.'),
  ('Questions page: eleven more answers, to objections raised in public comments on the author\'s posts.', 'Requested by the author. The comments were read, reworded and grouped; nobody is named or quoted.'),
  ('New page: "How the same comments read to different people", a close reading of the replies to the author\'s Men\'s Day post.', 'Requested by the author, who read them while grieving a friend, so that people can see what effect such replies have.'),
  ('Corrected on the thread page: a category the AI had titled "Men abusing the women who disagreed".', 'The AI wrote it from a misreading. The captured thread shows insults in every direction, and the harshest exchange was between two men. The error leaned the same way as the ones described in the AI\'s account on the ranking. The author\'s point that rough language depends on context and culture replaced it.'),
  ('Added to "What this page is after": the one question the page tries to answer.', 'The author\'s own statement of its scope: whether his vote is the best choice at the time, and nothing wider.'),
  ('New page: "Two posts that hold the whole country", the 2022 exchange between Pauline Hanson and Mehreen Faruqi read in layers.', 'Requested by the author, who holds that the exchange contains the whole picture of where the country is and that most people stop at one layer of it.'),
  ('All the code and data made public, and linked from the ranking.', 'The author: without it people would criticise the page, and they would be right to.'),
  ('New page linked from the ranking: "Change the rule and see what happens", with the scores published as a data file.', 'The author\'s idea: readers who care about the issue should be able to change the weights and the scores and see their own order.'),
  ('New section: a caveat that the AI\'s calibration has not been checked, with what a check would involve.', 'Requested by the author: "It\'s not personal, just accurate and fair." No score changed.'),
 ],
 '4': [
  ('New table: "The finding: no party passes every time".', 'The AI stated it after weighing the defence bill. The author accepted it as fair and asked for it to be on the page. No score changed.'),
  ('Wording corrected in the AI\'s account: "a score the author favours" replaced.', 'The author does not prefer any party. "Favours" was the AI\'s word. One Nation was placed first on one test, delivery of an office for men, and nowhere else.'),
  ('Links added to a submission form and a decisions page.', 'Requested by the author, so anyone can send evidence or a correction and see what was decided.'),
 ],
 '3': [
  ('New section: "Two new laws, read together", covering the Digital Duty of Care bill and the defence bill, with a table of how each party voted.', 'Requested by the author: both bills bear on freedom and have to be read as parts of one system.'),
  ('One Nation: power answerable to citizens 8 to 6.', 'It voted to pass the defence bill. This is the first revision that lowers the party the author had placed first on the delivery test.'),
  ('Greens: power answerable 5 to 6. Pocock 7 to 8. Lambie 6 to 5. Liberals 3 to 2.', 'Their votes on the defence bill.'),
  ('New section: "What happens to criticism". Labor: fair process 3 to 2.', 'Requested by the author. Ministers and the government-funded prevention body class criticism of the campaign as backlash and publish no test for telling the two apart.'),
  ('Steele-John entry: added what the Greens already knew. Greens: fair process 3 to 2.', 'Pointed out by the author. The party examined the earlier allegations in 2016 and found them not substantiated; police have since charged his former partner. The AI had both facts from its first search and left them out.'),
 ],  # what changed going INTO this version, and who supplied the reason
 '2': [
  ('New dimension, weight 3: "One standard for both sexes".', 'The author\'s earlier written conclusion that the fix is accountability at one standard, not more protection. The first model scored help for men and had no score for accountability.'),
  ('"Structural reform" renamed "Power answerable to citizens", and it now counts votes on laws that govern speech.', 'The author\'s stated priority: the ability of citizens to criticise and repeal power. Adds the Digital Duty of Care bill and the hate speech laws.'),
  ('One Nation\'s deduction for the "holiday" remark moved from equal value to one standard.', 'The remark fails the swap test; it does not change which way the party pushes the system. Counting it in both places would count it twice.'),
  ('New section: "What is measured, and what gets counted".', 'Survey, homicide, suicide and policing figures from the author\'s evidence review.'),
  ('Removed: an outside critic\'s counter-reading of Steele-John\'s statement, and the link to it.', 'The AI that drafted the page added it unasked, to the accused man\'s entry only. See "What the AI added" on the current page.'),
  ('New section: the AI\'s own account of what it added.', 'Requested by the author, so readers can see the bias with the evidence.'),
  ('Labor: equal value 3 to 2, power answerable 2 to 1. Greens: power answerable 7 to 5. Nationals and Liberals: power answerable 2 to 4 and 3.', 'Evidence listed in each party\'s entry on the current page.'),
 ],
}
# Drafts before anything was public. Party scores out of 10 at each step.
DRAFTS = [
 ('Draft 1', 'Five dimensions. Steele-John scored as Greens party score plus an adjustment.', 'First attempt at the author\'s criteria.',
  {'Steele-John':7.2,'One Nation':6.2,'Independents':'5.6–5.9','Nationals':4.2,'Liberals':4.0,'Labor':3.8,'Greens':3.7}),
 ('Draft 2', 'Steele-John scored on his own record. Labor\'s equal-value score cut. Repacholi marked down.', 'The author supplied Steele-John\'s public statement, Repacholi\'s absence, and Labor\'s 25 November package.',
  {'Steele-John':9.1,'One Nation':6.4,'Independents':'5.6–5.9','Nationals':4.2,'Liberals':4.0,'Labor':3.5,'Greens':3.7}),
 ('Draft 3', 'First dimension redefined: measured from today\'s women-only default, not from a party\'s internal balance.', 'The author pointed out the starting point is not level, and that women already have an office.',
  {'Steele-John':9.1,'One Nation':6.7,'Independents':'5.6–5.9','Nationals':4.2,'Liberals':4.0,'Labor':3.5,'Greens':3.7}),
 ('Version 1 (published)', 'Tyron Whitten credited for the office-for-men speeches. Preference order and its one condition added.', 'Found while checking the author\'s account of Senator Wong\'s answer.',
  {'Steele-John':9.1,'One Nation':6.9,'Independents':'5.6–5.9','Nationals':4.2,'Liberals':4.0,'Labor':3.5,'Greens':3.7}),
 ('Version 2 (published)', 'Sixth dimension added; one renamed; wider evidence.', 'The author\'s earlier evidence file.',
  {'Steele-John':9.1,'One Nation':6.9,'Independents':5.5,'Nationals':4.7,'Liberals':4.4,'Labor':2.8,'Greens':3.0}),
 ('Version 3 (published)', 'Two new laws and the handling of criticism added. Greens\' earlier finding on Steele-John added.', 'The author asked for the bills, the criticism evidence and the Greens\' own record to be included.',
  {'Steele-John':9.1,'One Nation':6.6,'Independents':'5.3–5.6','Nationals':4.7,'Liberals':4.2,'Labor':2.6,'Greens':3.0}),
 ('Versions 4 and 5 (published)', 'The finding that no party passes; submissions; the one outcome; the calibration caveat.', 'The author accepted the finding and asked for the rest.',
  {'Steele-John':9.1,'One Nation':6.6,'Independents':'5.3–5.6','Nationals':4.7,'Liberals':4.2,'Labor':2.6,'Greens':3.0}),
]


# What was said at each step: the author's request or point, then the AI's remarks to the author at the time,
# quoted from the working conversation. Only remarks about the ranking belong here. Add to this for every new version.
SAID = [
 ('Draft 1', [
  ('Author', 'Asked for a ranking on integrity and fairness, with party stance counted first, acts against one\'s own party for fairness counted above almost everything, Steele-John at the top, then One Nation, then the Greens.'),
  ('AI', 'Greens last, not third. They score 7 on structural reform but 2 on equal value of lives and 3 on fair process, and those two carry half the weight. Their published policies describe violence as violence against women and never mention male victims or male suicide.'),
  ('AI', 'Steele-John first, but provisional. The inquiry has not reported. He also acted in his own defence, not for someone else.'),
  ('AI', 'One Nation second, on two dimensions. I held equal value at 7 because Hanson called paid domestic violence leave a "holiday", which fails the "equally" half of your test. Its conduct integrity is 3.'),
  ('AI', 'Independents\' position is partly placeholder. I found no evidence on how they treat male victims or fair process, so those cells are neutral 5s.'),
  ('Author', 'Said there were not enough dimensions: the Greens abandoned that senator, so something was missing. The point is valuing men\'s and women\'s lives equally; help for men in crisis is being treated only as help for perpetrators.'),
  ('AI', 'A single "integrity" score can\'t hold a party that stands for reform yet drops its own senator; separate dimensions can.'),
 ]),
 ('Draft 2', [
  ('Author', 'Pointed to Steele-John\'s public statement: his own experience must not be used against women who are victims, and should be judged as one incident and nothing more. "Every factor intersected here."'),
  ('AI', 'His 18 October 2026 statement is the one act in the whole document that hits every dimension at once. This is also the test One Nation only half-passes: it counts men as victims but has discounted women\'s side.'),
  ('AI', 'I read his statement through press quotation, not the full six pages, and the phrase "nothing more and nothing less" was not in the quoted parts.'),
  ('AI', 'At least one critic reads the same passage the opposite way, as putting a moral burden on the people who asked for an investigation; the document notes this once.'),
  ('Note', 'That last remark is the unrequested counter-reading. It stayed in the first published version and was removed in version 2.'),
  ('Author', 'Reported that Labor\'s envoy for men\'s health did not attend the action to end male suicide because Parliament was not sitting, and asked for that to be weighed.'),
  ('AI', 'Weighted as you asked. The envoy role is not tied to sitting days and the reason given does not explain the absence. I could not find a published account of the absence, so it is recorded as reported by you.'),
  ('Author', 'Said Labor had recently made large national statements calling men the problem.'),
  ('AI', 'I did not find those words, but the framing is in the $217.6 million national package of 25 November 2026. Ministers mention men only as the source of violence. Nothing in it names or funds male victims.'),
 ]),
 ('Draft 3', [
  ('Author', 'If the accepted default is "only women", standing for men is an equal position, because it supplies what is missing.'),
  ('AI', 'Yes. I was scoring One Nation on how balanced its own statements are, when the right test is which way a party pushes the system from where the system sits now.'),
  ('AI', 'I left One Nation at 8, not 9, for one reason. The correction requires standing for men; it does not require remarks that discount women\'s side. That one point is exactly the gap between One Nation and Steele-John.'),
  ('Author', 'Women already have an office.'),
  ('AI', 'Your office point is now the opening argument. A call for an office for men is a call to match what already exists. The Office for Women\'s home in the Department of the Prime Minister and Cabinet is from my memory, not re-checked today.'),
 ]),
 ('Version 1', [
  ('Author', 'One Nation has to be preferenced first because it has the best chance of delivering an office for men, on one condition: Labor doing it while in government. Senator Wong has said she does not think it necessary; that could change.'),
  ('AI', 'I couldn\'t confirm she said it isn\'t necessary. An opinion piece reports that when Whitten asked at estimates, she pointed to the Special Envoy for Men\'s Health instead of answering why not; I did not read the transcript.'),
  ('AI', 'Finding Whitten also closed a gap from earlier: he gave the two Senate speeches I couldn\'t credit.'),
  ('AI', 'I could not confirm that the office for men is formal One Nation policy, as opposed to Whitten\'s own campaign. Your preference rests on One Nation delivering it, so that is worth pinning down.'),
  ('Author', 'Asked for the Greens leader to be shown last, to make plain the ranking is not against the Greens.'),
 ]),
 ('Version 2', [
  ('Author', 'Asked for the earlier evidence review to be read, because it held evidence the ranking was missing.'),
  ('AI', 'The model was missing your core conclusion: the fix is one standard, with women held accountable as full agents, and not more protection for anyone. I had scored "help for men" and never scored accountability.'),
  ('AI', 'I put a critic\'s counter-reading of Steele-John\'s statement on your public page without being asked. It is removed from the draft.'),
  ('AI', 'One Nation\'s "holiday" deduction moved. It now sits under one standard, where the same test cuts both ways.'),
  ('AI', 'Not re-checked today: the survey, homicide, suicide and bill-vote figures come from your earlier evidence review, and the page says so.'),
  ('Author', 'Asked for an account of the counter-reading to go on the page, because people do not believe the system carries a bias until shown one.'),
  ('AI', 'Every party got a line that softened the criticism. Steele-John, the one man on the page accused by women, got a hostile outside reading placed beside his own words. I did not look for a critic of the Labor ministers or of the seven letter-writers.'),
 ]),
 ('Version 3', [
  ('Author', 'Asked whether the two recent bills, on the digital duty of care and on defence, had been weighed, in the context of how they could be used in the system as a whole.'),
  ('AI', 'The Digital Duty of Care bill was only partly on the page, as a line in each party\'s score, and the defence bill was not on it at all.'),
  ('AI', 'One Nation voted for the defence bill. It called the first law "Orwellian machinery" and then voted with Labor and the Coalition for secret zones with no exception for journalists. This is the first revision that lowers a score you favour, and the page says so.'),
  ('Note', 'The author does not favour any party. "A score you favour" was the AI\'s wording and has been corrected on the page.'),
  ('AI', 'Defence bill votes come from news reports, not the division lists. I don\'t know who the 12 were in the 43 to 12 vote, so the Greens and One Nation have no entry there.'),
  ('Author', 'Asked for Labor\'s handling of criticism of the violence campaign to be included.'),
  ('Author', 'Pointed out the page left out the Greens\' own earlier investigation and the police findings: the party knew about the claims and had taken a stance it then abandoned.'),
  ('AI', 'I had the "not substantiated" statement and the charge report from my first search and left both off the page while adding the critic. That is now in the account section.'),
  ('AI', 'The police closing the complaint against Steele-John is his account. The charges against his former partner are reported by several outlets; her case has not been decided.'),
 ]),
 ('Version 9', [
  ('Author', 'Asked for one more thing to be added: support for trans men and trans women. Both need support. The fight is for men, it has large effects on trans people too, and neither group is completely included or excluded.'),
 ]),
 ('Questions page, after version 9', [
  ('AI', 'A second read of the comments found five things being said: whether the ranking rests on words or votes; that the author will not say what happened to him; that he is not objective because he is a man; why he does not work inside the Greens; and one commenter being pressed about a party\'s position on gender identity. I suggested answering the first four and leaving the fifth alone.'),
  ('Author', 'Gave his answer to all five and asked for all of them to go up as he said them, including his reason for not saying what happened to him: "I don\'t owe anyone anything so don\'t pretend I do."'),
  ('AI', 'Checked the new answers for bias afterwards. Three things in them were the author\'s views and not established by the page: that the Greens\' behaviour is cult-like, that hypocrisy is what moves people from the left to One Nation, and why the Greens leader acted as he did over Steele-John.'),
  ('Author', 'Had all three removed, along with his remarks on how these arguments operate, as finger-pointing and speculation that shift the issue away from the focus. "All we know is what happened to the party. If people have some explanation, they are welcome to submit evidence. Until then, there is a hole." Asked for his answer on what happened to him to be printed exactly as he wrote it, with nothing added or taken away.'),
  ('AI', 'The words-or-votes question cuts hardest at the party ranked highest. One Nation has never governed, most of its score rests on speeches and policy, and one of its two counted votes went against the rule. The answer says so.'),
 ]),
 ('Version 29', [
  ('Author', 'Does not like it. It feels like something for someone else. The page had continuity and he could see his thought process; the discontinuity means it is not his any more.'),
  ('AI', 'I had judged the reader\'s opening on whether it was clearer to a stranger. That was the wrong test. His opening states a position, and the new one explained the page and reassured the reader. I put his back and kept only the fix for the form being hard to find.'),
 ]),
 ('Version 28', [
  ('Author', 'Passed on a friend\'s feedback: they could not find where to submit, and they drafted a clearer opening. Asked for it to be published as an accepted criticism and adopted, with the AI\'s exceptions.'),
  ('AI', 'The friend was right on both points. The page never said plainly that it is one person showing how he decides his vote, and the form was one link among fifteen. I left out what no longer applies and one sentence I could not confirm as the author\'s.'),
 ]),
 ('Version 27', [
  ('Author', 'Does not believe the envoy, because a senior minister said the opposite. Asked for it to be tracked somewhere, and asked how a party can act like that. The envoy can be emailed if the question has not been answered.'),
  ('AI', 'The count records that he said it. It cannot record whether it is true, so that goes on a tracking page with the earlier statement beside it and a list of what would settle it either way. I drafted an email for the author to send; it has not been sent.'),
 ]),
 ('Version 26', [
  ('Author', 'Asked for ways to get Facebook data, and said the only usable numbers are the reactions on a specific comment and what type they are.'),
  ('AI', 'A public post can be read without logging in, including its top comments and the type of reaction on each. Replies cannot, so the politician\'s own replies still need the logged-in reader.'),
  ('AI', 'Going back through the thread already captured, I found a reply I had not reported. The envoy was asked whether there will ever be an office for men and whether he could push for it, and answered "yes. Working on that". It is the page\'s one ask, answered by the government\'s own envoy, and it is counted for him.'),
 ]),
 ('Version 25', [
  ('Author', 'Leaving that speech uncounted is correct. It is about women\'s experience, and if it never mentioned men, that is fine. He hopes the same privilege is given when talking about male victims.'),
  ('AI', 'I wrote it into the method so it binds the count in both directions. I checked the acts already counted against people: each one names men, as the source of violence or as a class told to act. None is a speech that simply did not mention them.'),
 ]),
 ('Version 24', [
  ('Author', 'Work out a way to get more data. Each person needs a score that generates a gamma bias quadrant, because a very high score now needs the bias shown beside it to say what the score means.'),
  ('AI', 'I used the Parliament\'s own record of speeches. It needs no login and covers all members, so it carries none of the risk to the author\'s Facebook account. I searched 24 phrases in mirrored pairs, one about women and one about men for each of the four situations.'),
  ('AI', 'Before turning any speech into an act I read it in full. Two people in the higher blocks gained acts and one lost a point: the senator credited for asking for fair process also told the Senate that men need to step up and take responsibility, with men appearing only as the source of violence. That is the same standard already applied to a minister, so it counts against him.'),
  ('AI', 'The envoy\'s number rose by two. On the day the period starts he told the House that men who experience abuse need to be listened to and helped. The author had asked for him to be marked down; the record gives him more for than against.'),
 ]),
 ('Version 23', [
  ('Author', 'The things that were removed can be included too. They may be important. But the page cannot include everything, and it has to follow its own rules for anything to mean anything.'),
  ('AI', 'They are back on the page in a separate list, each with its source and the way it would have counted, and none of them changes anyone\'s number.'),
 ]),
 ('Version 22', [
  ('Author', 'Set a date: the day the allegations against the senator were made public. If that removes the media conference, so be it. The page needs a bound people can understand.'),
  ('AI', 'The date is 15 October 2026. Applying it removes thirteen acts, six that counted against people and seven that counted for them, and takes four people out of the blocks. One of the acts it removes is the one the author asked me to add four versions ago.'),
 ]),
 ('Version 21', [
  ('Author', 'Said the envoy had reported the absence in a Facebook post or comment, and to look harder.'),
  ('AI', 'It was there. My first search had failed because I gave the reader shortened post addresses, and I had reported that search as done when it had captured the wrong pages. Searched properly, his reply is under his own post from the day before the event.'),
 ]),
 ('Version 20', [
  ('Author', 'Check the politicians\' Facebook posts for Men\'s Day and for violence against women; they can be sorted by topic and counted. It does not have to be thorough: say what was picked and how it was counted. No need to show him first, since politicians are accountable for what they publish. Keep it unbiased.'),
  ('AI', 'I read about fifty recent posts from each of eleven pages and counted them with a rule that a computer applies the same way to everyone. I added only one kind of act from it, a post marking International Men\'s Day, because it needs no judgment. It raises the number of one person in the lowest blocks as well as three in the higher ones.'),
  ('AI', 'I did not turn the posts about violence into acts. Whether a post that names only women as victims moves away from the point is a judgment, and the author was not there to make it. The counts and the quotes are on the page instead. One post that names two men as victims of a killing is noted, because the word count would have missed it.'),
  ('AI', 'Not captured: how many reactions each post had. The reader did not pick the numbers up.'),
 ]),
 ('Version 19', [
  ('Author', 'Asked which act he had witnessed himself. He is the one person who gets to decide that, because he owns the liability: it is his page. Other people do not get that. He can qualify the claim and publish it.'),
  ('AI', 'Restored, marked as his account. I looked for a post in which the envoy reports the absence himself and did not find one. His own post about that day places him at an event in his electorate, and the act links to it.'),
 ]),
 ('Version 18', [
  ('Author', 'If a claim has no corrections, it is not considered challenged. He wants to be able to hand over a piece of paper that shows he made every effort to be fair against someone with a lot more power than him.'),
  ('AI', 'I wrote the record from the change history, and included a section on what has not been done, because a record that lists only the efforts would not be a fair one. The main gap is that nobody counted on the page has been told directly.'),
 ]),
 ('Version 17', [
  ('Author', 'Silencing criticism is a deliberate act. If the mechanisms for critique are rejected as viable and litigation is preferred, that is an action against the objective.'),
  ('AI', 'It is consistent with the rest of the page, and unlike silence it has a source: a legal letter or a filing is a document. I added it on that condition, that the act is counted only when there is a document to point to.'),
 ]),
 ('Version 16', [
  ('Author', 'Add a disclaimer in the method. This page is not correct. It is the best we can do with published information and takes a biased stance. It does not aim to misrepresent people and never aimed to be neutral. It aimed to be as honest as possible given the stance and how people have acted. Anyone can verify or challenge it.'),
  ('AI', 'Added as written. One clause of his instruction, about what happens when a correction is not made, could be read two ways, so I left it off and asked him which he meant.'),
 ]),
 ('Version 15', [
  ('Author', 'The event where certain members stood beside the writer is an act, and has to be added. A politician\'s Facebook page is an official channel and should be treated as a source.'),
  ('Author', 'Did any of them criticise it? The absence of that is also an act. A lot of this feeds on not calling out, because doing so would cost political capital. It is weaponised silence.'),
  ('AI', 'I found no politician criticising it. I agreed about the mechanism and advised against giving individuals a number for silence: silence has no source, everyone is silent about almost everything so someone has to choose which silences count, and the list of members with nothing counted already carries it.'),
  ('Author', 'What is being measured is what a stance costs in political capital, and the cost is not even: calling out another party costs less than calling out your own. It cannot be measured, so raw unweighted numbers that people can see are not equal are better. He does not want to contact politicians yet; it means more if people choose to engage.'),
 ]),
 ('Version 14', [
  ('Author', 'The method shows what people do and counts any action. It makes the case for the other side with the greatest concessions and generosity. That allows one ace card: list every person who did not get a number, and choose what that group is called. It is a judgment, not an abstract letter. All it takes to move is any single thing, no matter how small.'),
  ('AI', 'I said once that nobody has searched each member\'s record, so for about 210 named people the judgment would rest on our not having looked, and suggested a name that judges the record and not the person.'),
  ('Author', 'He is not required to find that politicians have done anything; there is a place where people can do that. The title: "Blind, Avoidant, Inactive, or Ignorant. (Are we wrong? Tell us here)".'),
  ('Author', 'The judgment is not about people who took a stance against. That is perfectly fine, and better in fact.'),
  ('AI', 'The names come from the public membership lists of both houses as they stood on 30 November 2026. The Senate list showed 75 current senators for 76 seats.'),
 ]),
 ('Version 13', [
  ('Author', 'Every act has to be linked to a source.'),
  ('AI', 'I found the sources for the six acts that had none. Checking them turned up an error of mine: the sentence about courage, strength, leadership and protection, which I had credited to a minister since version 3, was said by someone else at the same event. I removed it, and her number fell by one.'),
  ('AI', 'One act had no published source at all, the envoy\'s absence from the action to end male suicide, which the author witnessed. Under the rule it comes off, and that person\'s number rises by one.'),
 ]),
 ('Version 12', [
  ('Author', 'Remove anything that claims anything about any party. Put people in blocks with names in a drop-down, call each block by a name with no connection to a party, and mix everyone who shares a number. The point is to reject what drives the tribalism: a group that does the same thing is not the same party.'),
  ('AI', 'I agreed, and suggested naming each block by what its members did, because a neutral letter is decoded in seconds and then looks like hiding.'),
  ('Author', 'Keep the letters. If people want to talk about it they can call it block C, until there is enough data that the blocks stop making sense. People with nothing found are not in the ranking: not commenting is not neutral, but leaving them out is kinder.'),
  ('AI', 'With party gone, a party score has nowhere to sit, so each person has to be counted on their own record. I proposed a plain count of kinds of act, +1 or −1. Its weakness is that asking for an office for men counts the same as taking a job title.'),
  ('Author', 'Does not like it, and accepts it as the way to do this. It strips nuance that is important to him, and it is fair to the purpose.'),
  ('AI', 'Three consequences I pointed out before building: the "all other" rows disappear; Barnaby Joyce drops out, because his floor-crossings were on other matters; and six recorded acts have no source link and are marked as needing one.'),
 ]),
 ('Version 11', [
  ('Author', 'Found gamma bias and judged it directly relevant. His reading: it exists now and is driving Labor\'s actions. Nobody is trying to harm men; they are working from a model that creates harm through actions meant to help. Removing the bias is both the reason for the office for men and its sole job until it is gone. It is narrow and measurable, it respects Labor\'s efforts, and it does not call for women to be less safe.'),
  ('AI', 'It is a published name for the pattern the page already documents. It is a framework and not a finding: I found no independent test of it, most favourable material comes from one centre, and it has been criticised in print. I advised using it as a label and keeping the Bureau of Statistics and the national plan as the evidence, so that a critic who attacks the theory still has to answer the numbers.'),
  ('Author', 'Run the theory against Labor policy and Our Watch and just show what comes out. Put it there, let people think, and reject any pull towards telling people what to think.'),
  ('AI', 'I counted matching phrases about women and about men in the National Plan and in Our Watch\'s framework, and quoted whole every sentence either document has on men who are harmed or women who use violence. The page gives the counts and the quotes with no verdict. I removed my own section explaining how help turns into harm, and the column that said whether each row matched the theory.'),
  ('AI', 'One place I did not write it as the author put it. The page shows the pattern in what the government publishes. It does not claim to show what is in anyone\'s mind, because nothing on the page can show that.'),
 ]),
 ('Version 10', [
  ('Author', 'There is too much drift. Pick a single point and reject anything that does not address it directly: a strong coherent stance backed by evidence, with one suggested ask as a solution. Everything else gets archived.'),
  ('Author', 'The more the site drifts, the more people can pull it away through the submission form. Rejecting something as not relevant is a strong defence, and he has to hold to it too.'),
  ('Author', 'The rule covers the questions page too. The question about him can be answered "it is not relevant": even if nothing had happened to him the issue would still exist, and anything that aims to take away from that is not relevant.'),
  ('Author', 'Any question that is not relevant gets the same answer, "It\'s not relevant", with no variation and nothing added.'),
  ('AI', 'I archived the exchange page and ten questions, and put the point, the evidence and the ask at the top. Two of the six scoring dimensions, power answerable to citizens and conduct integrity, do not address the point directly either. Removing them changes the order, so I have not done it without the author seeing the result first.'),
 ]),
 ('Version 7', [
  ('Author', 'Said the suggestion had come from a party supporter, a woman who strongly supports women and who saw the affair as gender being used as a weapon. Said that if the source could not be found the claim would not be made, even as circumstantial: "I am not going around inventing conspiracies."'),
  ('AI', 'I found commentary that makes the argument you remember, about women\'s safety being used for political ends, and that asks who benefits if he is not in Parliament. It does not mention the leadership ballot or any candidate in it. By your own test the claim comes out.'),
  ('Author', 'Put a further possibility: that the losing candidate saw a man win over a woman and acted with her faction to even it, and that the party would keep this quiet.'),
  ('AI', 'I can see how that story could be told. There is no evidence for it, the one person with a stated theory of the motive points somewhere else, and "they would hide it" means nothing could ever count against it. The page criticises seven people for accusing a man on the strength of what they had heard. This would be the same act toward a woman.'),
  ('Author', 'Said the leader\'s action was dishonourable, and that this is his own statement: the leader did what he thought right, may have followed process, and it was wrong.'),
  ('AI', '"It\'s why Shoebridge acted dishonourably" I can\'t support either. What\'s on record is that he announced a leave Steele-John disputes. Why he did it isn\'t known.'),
  ('Note', 'The AI treated a judgment of an act as a claim about motive that needed evidence. The author\'s judgment did not depend on motive. The AI withdrew the objection.'),
  ('Author', 'Said the file on Steele-John was made to protect him fairly, recorded a finding in his support, and was then used against the purpose it was made for; and that the AI was showing bias in how it saw this, which it needed to record.'),
  ('AI', 'You are right about what I did. From the first draft I described that file in the newspaper\'s terms, as a media-management dossier and a mark against the party, and for a time as something unfair to him. He had said what it was for, and the party had said the allegations in it were not substantiated. I took the hostile description as the neutral one.'),
 ]),
 ('Version 6', [
  ('Author', 'Raised a suggestion he had heard: that the attack on Steele-John was set off by the result of the Greens leadership ballot. Asked for it to be stated explicitly, with each part given exactly the support it is owed, neither under nor over by the smallest amount.'),
  ('AI', 'Established: the letter came from inside the party, from seven members, none a direct complainant, thirteen days after the ballot. One outlet reports Steele-John is understood to have backed Shoebridge. The link to the ballot is circumstantial. I found no source connecting the letter to any candidate in it, and Steele-John himself points to preselections in Western Australia.'),
 ]),
 ('Version 5', [
  ('Author', 'Asked how the page could show plainly which group it does not belong to, given how criticism of this kind gets labelled.'),
  ('AI', '"Manosphere" isn\'t a legal category; it\'s assigned by markers: opposing women\'s equality, asserting male primacy, and hostility or violence toward women. So the way to show you\'re outside the group is a dated public record that fails each marker.'),
  ('Author', 'Said there is no preferred party and no position held other than a single outcome, with no certainty that the outcome would have any effect.'),
  ('AI', 'Then the section I drafted is wrong in shape. It reads like a platform, and you don\'t have one. "I don\'t know if this will have any effect, and here is how you\'d tell" is a stronger line than any list of commitments.'),
  ('Author', 'Harm by men against women cannot be prevented without understanding the reason for the attack. That means modelling the attack side, which could show something not currently measured: the actions of women. This accuses women of nothing. Good outcomes cannot depend on everyone feeling comfortable if the evidence shows a more complex pattern.'),
  ('AI', 'It is hard to write, and it\'s also ordinary method everywhere outside this subject. Explaining an attack is not excusing it: the person who attacks is responsible for attacking.'),
  ('AI', 'When researchers studied women who killed their male partners, they found entrapment. The remedy was exits. Dugan, Nagin and Rosenfeld found that the long fall in partner homicide in the United States was mainly a fall in men being killed. Modelling the attacker\'s reasons, without excusing the killing, saved men\'s lives.'),
  ('Note', 'That last remark overstated the study, which found mixed support. The AI checked before publishing and left the claim off the page. It is described in the calibration caveat.'),
  ('AI', 'I assumed the single outcome is the office for men, since you didn\'t say otherwise.'),
  ('Author', 'The outcome is equality for men and women, which is more complex than one person can assess or implement. Only an office for men standing next to, not in opposition to, the Office for Women could hope to achieve it.'),
  ('Author', 'Passed on an observation someone made: the author once ran against Barnaby Joyce and now votes in a way that aligns with him. What they have in common is crossing the floor on things that matter.'),
  ('AI', 'It\'s the page\'s own logic showing up. You ran against him on the politics and land near him on that one behaviour, which is what you\'d expect from a rule that ignores left and right. The page keeps his credit small, at +0.3, because those votes weren\'t about fairness between men and women.'),
  ('Author', 'Asked for one caveat at the end: the AI\'s own calibration needs checking. "It\'s not personal, just accurate and fair."'),
 ]),
 ('Version 4', [
  ('AI', 'On greatest chance of success, the evidence now says no party votes your way every time: One Nation wants the office for men and voted for the defence bill; the Greens and Pocock voted against the defence bill and offer nothing on men.'),
  ('Author', 'Accepted the finding as fair and asked for it to be on the page, described as a result the scoring generated.'),
  ('AI', 'Pocock\'s score is half placeholder. His votes are good where I found them, but there is nothing on record from him about male victims, an office for men, or one standard, and I don\'t know how he voted on the Digital Duty of Care bill.'),
  ('Author', 'Asked for a way for anyone to submit evidence for evaluation, with each decision posted, with or without reasons.'),
 ]),
]

class Blocks(HTMLParser):
    BL = {'h1','h2','h3','p','li','tr','dt','dd','blockquote'}
    def __init__(s):
        super().__init__(); s.out=[]; s.cur=None; s.tag=None; s.depth=0; s.sec=''; s.on=False
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='div' and 'wrap' in (a.get('class') or '').split(): s.on=True
        if not s.on: return
        if s.cur is None:
            if t in s.BL or (t=='div' and 'row' in (a.get('class') or '').split()):
                s.cur=[]; s.tag=t; s.depth=1
        elif t==s.tag:
            s.depth+=1
            if s.cur: s.cur.append(' · ')
        elif t in ('td','th','div','span') and s.cur and not s.cur[-1].endswith(' '): s.cur.append(' · ' if t in('td','th') else ' ')
    def handle_endtag(s,t):
        if s.cur is not None and t==s.tag:
            s.depth-=1
            if s.depth==0:
                txt=re.sub(r'\s+',' ',''.join(s.cur)).strip(' ·')
                if s.tag=='h2': s.sec=txt
                if txt: s.out.append((s.sec, s.tag, txt))
                s.cur=None
    def handle_data(s,d):
        if s.cur is not None: s.cur.append(d)
def blocks(path):
    p=Blocks(); p.feed((HERE/path).read_text()); return p.out
def scores(path):
    t=(HERE/path).read_text()
    return [(html.unescape(n), float(sc)) for n,sc in re.findall(r'<div class="who"><b>(.*?)</b>.*?<div class="sc">([\d.]+)</div>', t)]
E=html.escape
# ---------------------------------------------------------------- the count: blocks and each person's record
# count.json is the source: [name, role, [[+1 or -1, act, source as HTML], ...]]. Every act must carry a link.
import json, html, re
START='2026-10-15'   # the day the allegations against Senator Steele-John became public; earlier acts are kept in count.json and not counted
COUNT_ALL=json.loads((HERE/'count.json').read_text())
COUNT=[[n,r,[a[:3] for a in acts if a[3]>=START]] for n,r,acts in COUNT_ALL]; COUNT=[c for c in COUNT if c[2]]
_tot=lambda acts: sum(a[0] for a in acts)
SJ=json.loads((HERE/'said.json').read_text()); CELLS=['Doing good','Doing harm','Receiving good','Receiving harm']
_pc={x['phrase']:(x['cell'],x['sex']) for x in SJ['phrases']}
def quad(name):
    g={c:{'women':set(),'men':set()} for c in CELLS}
    for sp_ in SJ['speeches']:
        if sp_['speaker']!=name: continue
        for ph in sp_['phrases']:
            c,sx=_pc[ph]; g[c.capitalize()][sx].add(sp_['id'])
    return {c:(len(g[c]['women']),len(g[c]['men'])) for c in CELLS}
def quad_html(name, anchor=True):
    g=quad(name); n=sum(a+b for a,b in g.values())
    if not n: return '<p class="src">Speeches in Parliament in the period: none used any of the phrases counted.</p>'
    return '<table class="quad"><tr><th>Speeches in Parliament</th><th>About women</th><th>About men</th></tr>'+''.join(f'<tr><td>{c}</td><td>{g[c][0]}</td><td>{g[c][1]}</td></tr>' for c in CELLS)+'</table>'+(f'<p class="src"><a href="{BASE}said/#{re.sub(r"[^a-z]","",name.lower())}">The speeches behind these numbers</a></p>' if anchor else '')
_fmt=lambda n: ('+' if n>0 else '−' if n<0 else '')+str(abs(n))
_nums=sorted({_tot(a) for _,_,a in COUNT},reverse=True); _let={n:'ABCDEFGHIJ'[i] for i,n in enumerate(_nums)}
for nm,_,acts in COUNT:
    for v,t,src in acts: assert v in (1,-1) and '<a href="http' in src, ('every act needs a linked source', nm, t)
_bl=''
for n in _nums:
    mem=[(i,p) for i,p in enumerate(COUNT) if _tot(p[2])==n]
    _bl+=f'<details class="blk"><summary><b>Block {_let[n]}</b><span class="num">{_fmt(n)}</span><span class="cnt">{len(mem)} {"person" if len(mem)==1 else "people"}</span></summary><ul>'+''.join(f'<li><b>{E(p[0])}</b>, {E(p[1])}. <a href="#p{i}">Record</a></li>' for i,p in mem)+'</ul></details>\n'
_rc=''.join(f'<div id="p{i}" class="person"><h3>{E(nm)} <span class="n">{_fmt(_tot(acts))}</span></h3><ul>'+''.join(f'<li><b>{"+1" if v>0 else "−1"}</b> {t} <span class="src">Source: {src}.</span></li>' for v,t,src in acts)+'</ul>'+quad_html(nm)+'</div>\n' for i,(nm,role,acts) in enumerate(COUNT))
_ix=(HERE/'index.html').read_text()
_MON=['January','February','March','April','May','June','July','August','September','October','November','December']
_dt=lambda d: f"{int(d[8:])} {_MON[int(d[5:7])-1]} {d[:4]}" if d[5:]!='01-01' else d[:4]
_old=sorted([(a[3],n,a) for n,r,acts in COUNT_ALL for a in acts if a[3]<START], reverse=True)
_ob='<details class="blk"><summary><b>'+str(len(_old))+' earlier acts</b><span class="cnt">on the record, not counted</span></summary><ul>'+''.join(f'<li><b>{E(n)}</b>, {_dt(d)}. {a[1]} <span class="src">Would have counted {"+1" if a[0]>0 else "−1"}. Source: {a[2]}.</span></li>' for d,n,a in _old)+'</ul></details>'
_ix=re.sub(r'(<!--old-->).*?(<!--/old-->)', lambda m: m.group(1)+_ob+m.group(2), _ix, count=1, flags=re.S)
_ix=re.sub(r'(<div class="blocks">\n).*?(  </div>)', lambda m: m.group(1)+_bl+m.group(2), _ix, count=1, flags=re.S)
_ix=re.sub(r'(<section id="people">.*?</p>\n)(?:<div id="p\d+".*?</div>\n)+(</section>)', lambda m: m.group(1)+_rc+m.group(2), _ix, count=1, flags=re.S)
_mem=json.loads((HERE/'members.json').read_text()); _in={nm for nm,_,_ in COUNT}
_all=[(f,l,'Member') for f,l in _mem['house']]+[(f,l,'Senator') for f,l in _mem['senate']]
_miss=[n for n in _in if n not in {f+' '+l for f,l,_ in _all}]; assert not _miss, ('counted person not in the membership list', _miss)
_rest=sorted([(l,f,k) for f,l,k in _all if f+' '+l not in _in], key=lambda x:(x[0].lower(),x[1].lower()))
_rs=f'<details class="blk"><summary><b>{len(_rest)} people</b><span class="cnt">open to see every name</span></summary><ul class="cols">'+''.join(f'<li>{E(f)} {E(l)}, {k}</li>' for l,f,k in _rest)+'</ul></details>'
_ix=re.sub(r'(<!--rest-->).*?(<!--/rest-->)', lambda m: m.group(1)+_rs+m.group(2), _ix, count=1, flags=re.S)
_ix=re.sub(r'<span id="restn">\d*</span>', f'<span id="restn">{len(_rest)}</span>', _ix)
(HERE/'index.html').write_text(_ix)
print('listed', len(_rest), 'members with nothing counted')
_strip=lambda x: html.unescape(re.sub(r'<[^>]+>','',x))
(HERE/'data.json').write_text(json.dumps({'version':VERSIONS[-1][0],'date':VERSIONS[-1][2],'source':BASE,
 'method':'Each kind of act on the public record that moves toward the point counts +1; each that moves away counts -1. The number is the total. People with the same number share a block. People with nothing on the record about the point are not listed.',
 'point':"Men's and women's lives should be valued equally.",
 'people':[{'name':nm,'role':role,'number':_tot(a),'block':_let[_tot(a)],'acts':[{'value':v,'act':_strip(t),'source':_strip(src),'link':re.search(r'href="([^"]+)"',src).group(1).replace('&amp;','&')} for v,t,src in a]} for nm,role,a in COUNT]},indent=1,ensure_ascii=False))
print('built the count:', len(COUNT), 'people in', len(_nums), 'blocks; every act has a linked source')

cur=(HERE/'index.html').read_text(); cur11=(HERE/'v11'/'index.html').read_text()
style=cur[cur.index('<style>'):cur.index('</style>')+8]
fonts=re.search(r'<link rel="stylesheet" href="https://fonts[^>]+>',cur).group(0)
extra='''<style>
.diff{display:flex;flex-direction:column;gap:.5rem}
.diff div{padding:.45rem .7rem;font-size:.9rem;max-width:72ch;border-left:4px solid var(--line);background:var(--surface)}
.diff .del{border-color:var(--alp);text-decoration:line-through;text-decoration-color:var(--alp);color:var(--muted)}
.diff .ins{border-color:var(--grn)}
.diff .lab{font-family:var(--mono);font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);display:block;text-decoration:none}
.up{color:var(--grn)} .down{color:var(--alp)}
.said{display:flex;flex-direction:column;gap:.5rem}
.said div{padding:.5rem .75rem;font-size:.92rem;max-width:72ch;border-left:4px solid var(--line);background:var(--surface)}
.said .s-ai{border-color:var(--accent)} .said .s-author{border-color:var(--ind)} .said .s-note{border-color:var(--alp);font-style:italic}
.said .lab{font-family:var(--mono);font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);display:block}
.banner{background:var(--accent-soft);border-bottom:2px solid var(--accent);padding:.7rem max(16px,env(safe-area-inset-right,0px)) .7rem max(16px,env(safe-area-inset-left,0px));font-size:.92rem}
</style>'''
def page(title, desc, canon, body, noindex=False):
    return f'''<!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} — meow-meow.io</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">{'<meta name="robots" content="noindex">' if noindex else ''}
{fonts}
{style}
{extra}</head><body>
{body}<script src="/lightbox.js" defer></script>
</body></html>
'''
def diff_html(old,new):
    a=[b[2] for b in old]; b=[x[2] for x in new]; out=[]; last=None; n_del=n_ins=0
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal': continue
        sec=(new[j1][0] if j1<len(new) and j2>j1 else old[i1][0]) or 'Top of page'
        if sec!=last: out.append(f'<h3>{E(sec)}</h3>'); last=sec
        for k in range(i1,i2): out.append(f'<div class="del"><span class="lab">removed</span>{E(a[k])}</div>'); n_del+=1
        for k in range(j1,j2): out.append(f'<div class="ins"><span class="lab">added</span>{E(b[k])}</div>'); n_ins+=1
    return '\n'.join(out), n_del, n_ins

body=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · change record</div>',
 '<h1>How this page has changed</h1>',
 '<p class="lede">The ranking is revised when the evidence changes. Every published version stays readable, and every change is listed here with the reason for it and who supplied that reason.</p>',
 f'<p class="note"><a href="{BASE}">Back to the current ranking</a> · <a href="#said">What was said at each step</a> · <a href="#drafts">Before it was published</a></p></section>',
 '<section><h2>Published versions</h2><div class="tw"><table><tr><th>Version</th><th>Published</th><th>What it is</th><th>Read it</th></tr>']
for i,(v,path,date,what) in reversed(list(enumerate(VERSIONS))):
    curv = i==len(VERSIONS)-1
    url = BASE if curv else f'{BASE}v{v}/'
    body.append(f'<tr><td class="t">Version {v}{" (current)" if curv else ""}</td><td>{date}</td><td>{E(what)}</td><td><a href="{url}">Open</a></td></tr>')
body.append('</table></div></section>')
for i in range(len(VERSIONS)-1,0,-1):
    (ov,op_,od,_),(nv,np_,nd,_)=VERSIONS[i-1],VERSIONS[i]
    body.append(f'<section id="v{nv}"><h2>Version {ov} to version {nv}</h2>')
    body.append('<h3>What changed, and why</h3><div class="tw"><table><tr><th>Change</th><th>Reason, and where it came from</th></tr>'+''.join(f'<tr><td>{E(c)}</td><td>{E(w)}</td></tr>' for c,w in NOTES.get(nv,[]))+'</table></div>')
    so=dict(scores(op_)); sn=scores(np_)
    body.append('<h3>Scores before and after</h3><p class="how"><b>How to read this:</b> scores are out of 10, higher is better. Change is the new score minus the old one. A change under about 0.5 is inside the margin of judgment. Rows are in the new order.</p><div class="tw"><table><tr><th class="n">#</th><th>Who</th><th class="n">Version '+ov+'</th><th class="n">Version '+nv+'</th><th class="n">Change</th></tr>')
    for k,(n,sc) in enumerate(sn,1):
        o=so.get(n); d='' if o is None else ('no change' if abs(sc-o)<0.05 else f'{sc-o:+.1f}')
        cls='' if o is None or abs(sc-o)<0.05 else (' up' if sc>o else ' down')
        body.append(f'<tr><td class="n">{k}</td><td class="t">{E(n)}</td><td class="n">{"new" if o is None else f"{o:.1f}"}</td><td class="n">{sc:.1f}</td><td class="n{cls}">{d}</td></tr>')
    body.append('</table></div>')
    dh,nd_,ni_=diff_html(blocks(op_),blocks(np_))
    body.append(f'<h3>Every changed passage</h3><p class="how"><b>How to read this:</b> the two versions are compared block by block: each paragraph, list item, table row and ranking row. Struck-through blocks with a red edge were in version {ov} and are gone. Blocks with a green edge are new in version {nv}. A reworded block shows as one removed and one added. Unchanged blocks are not shown. {nd_} blocks removed, {ni_} added.</p><div class="diff">{dh}</div></section>')
body.append('<section id="said"><h2>What was said at each step</h2><p>The ranking was built in conversation between the author and an AI model, Claude. These are the points the author made and what the AI said back at the time, in order. The AI\'s remarks are quoted from that conversation, including where it could not confirm something, where it disagreed, and where it was later shown to be leaning one way. Only remarks about the ranking are included.</p><p class="how"><b>How to read this:</b> "Author" lines summarise what the author asked or argued. "AI" lines are the AI\'s own words to the author, trimmed but not reworded; "you" in them means the author. "Note" lines were added afterwards.</p>')
for step,lines in SAID:
    body.append(f'<h3>{E(step)}</h3><div class="said">'+''.join(f'<div class="s-{w.lower()}"><span class="lab">{w}</span>{E(t)}</div>' for w,t in lines)+'</div>')
body.append('</section>')
names=list(DRAFTS[0][3])
body.append('<section id="drafts"><h2>Before it was published</h2><p>The ranking went through three drafts before the first public version. The published versions are in the same table so the whole path can be read in one place. They are listed because the direction of the changes is part of the argument: every revision followed evidence or reasoning the author supplied or asked for, and the AI drafting the page started none of them.</p><p class="how"><b>How to read this:</b> each row is one step. Scores are out of 10, higher is better. Steele-John is one person; the other columns are party scores.</p><div class="tw"><table><tr><th>Step</th><th>What changed</th><th>What prompted it</th>'+''.join(f'<th class="n">{E(n)}</th>' for n in names)+'</tr>')
for st,what,why,sc in DRAFTS:
    body.append(f'<tr><td class="t">{st}</td><td>{E(what)}</td><td>{E(why)}</td>'+''.join(f'<td class="n">{sc[n]}</td>' for n in names)+'</tr>')
body.append(f'</table></div></section><footer>Generated from the published pages themselves by <a href="{REPO}/blob/main/build-changes.py">a script anyone can read</a>. Nothing here is edited by hand except the reasons and the quoted remarks. The same repository keeps its own history of every file.</footer></div>')
(HERE/'changes'/'index.html').write_text(page('Fairness Ticket changes','Every published version of the Fairness Ticket ranking, with what changed and why.',BASE+'changes/','\n'.join(body)))
# archive banners
for i,(v,path,date,what) in enumerate(VERSIONS[:-1]):
    t=(HERE/path).read_text()
    t=re.sub(r'<div class="banner">.*?</div>\n','',t,flags=re.S)
    ban=f'<div class="banner"><b>Archived: version {v}, {date}.</b> This is not the current ranking. <a href="{BASE}">Read the current version</a> · <a href="{BASE}changes/">See what changed and why</a></div>\n'
    if '.banner{' not in t: t=t.replace('</head>',extra+'</head>',1)
    if 'name="robots"' not in t: t=t.replace('</head>','<meta name="robots" content="noindex"></head>',1)
    t=t.replace('<body>\n','<body>\n'+ban,1)
    (HERE/path).write_text(t)
print('built changes/ and', len(VERSIONS)-1, 'archive page(s)')

def archived(html_text, what):
    ban=f'<div class="banner"><b>Archived.</b> {what} It is kept for the record, is not part of the current argument, and is not open to submissions. <a href="{BASE}">Go to the current ranking</a> · <a href="{BASE}changes/">See the change record</a></div>\n'
    t=html_text.replace('</head>','<meta name="robots" content="noindex"></head>',1) if 'name="robots"' not in html_text else html_text
    return t.replace('<body>\n','<body>\n'+ban,1)

# ---------------------------------------------------------------- submissions and decisions
# decisions-data.json is a list of objects, newest first:
#   {"id":"FT-…","received":"29 November 2026","decided":"…","summary":"what was submitted, in our words",
#    "decision":"added" | "not added" | "considering", "reasons":"text" or null, "version":"4" or null, "quote":"their words, only with consent" or null,
#    "challenges":[{"id":"FT-…","received":"…","outcome":"considering" | "stands" | "changed","reasons":"text" or null}]}
# When a challenge changes a decision, set "decision" to "added" and keep the challenge listed.
import json
form_css='''<style>
form{display:flex;flex-direction:column;gap:1.1rem;max-width:68ch}
label{display:block;font-weight:600;margin-bottom:.3rem}
.hint{display:block;font-weight:400;font-size:.86rem;color:var(--muted)}
input[type=text],textarea,select{width:100%;box-sizing:border-box;background:var(--surface);color:var(--fg);border:1px solid var(--line);padding:.6rem .7rem;font:inherit}
textarea{min-height:9rem;resize:vertical}
input:focus-visible,textarea:focus-visible,select:focus-visible,button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.check{display:flex;gap:.6rem;align-items:flex-start}.check input{margin-top:.35rem}.check label{font-weight:400;margin:0}
.hp{position:absolute;left:-9999px}
button{align-self:flex-start;font:inherit;font-weight:600;background:var(--accent);color:var(--bg);border:0;padding:.7rem 1.3rem;cursor:pointer}
.err{color:var(--alp);font-weight:600}
.ok{background:var(--accent-soft);border-left:6px solid var(--accent);padding:1rem 1.1rem}
.pill{font-family:var(--mono);font-size:.78rem;padding:.1rem .5rem;border:1px solid var(--line);white-space:nowrap}
</style>'''
PHP_HEAD=r'''<?php
// Submissions for the Fairness Ticket. Appended to a file outside the web root and, if a notify address is configured, emailed to the author.
// Nothing submitted here is ever shown publicly by this script. Decisions are published by hand on /fairness-ticket/decisions/.
declare(strict_types=1);
$DIR   = dirname(rtrim((string)$_SERVER['DOCUMENT_ROOT'], '/')) . '/fairness-inbox';   // one level above the public folder, so it is never served
$INBOX = "$DIR/submissions.jsonl"; $RATE = "$DIR/rate.json"; $NOTIFY = "$DIR/notify-to";
$KINDS = ['evidence' => 'New evidence about a person or party', 'correction' => 'A correction to something on the page',
          'missing' => 'A person or party that should be scored', 'argument' => 'An argument about the rule or the weights',
          'challenge' => 'A challenge to a decision already posted'];
$pre = preg_match('/^FT-[0-9]{6}-[0-9a-f]{5}$/', (string)($_GET['challenge'] ?? '')) ? (string)$_GET['challenge'] : '';
$sent = false; $err = ''; $id = '';
function field(string $k, int $max): string { $v = trim((string)($_POST[$k] ?? '')); return mb_substr($v, 0, $max); }
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  if (($_POST['website'] ?? '') !== '') { $sent = true; $id = 'FT-received'; }   // honeypot: bots fill it, people never see it
  else {
    $kind = field('kind', 20); $about = field('about', 200); $claim = field('claim', 6000); $source = field('source', 3000);
    $name = field('name', 120); $contact = field('contact', 200); $quote = isset($_POST['quote']); $ref = field('ref', 40);
    if (!isset($KINDS[$kind])) { $kind = 'evidence'; }
    if ($claim === '' || $source === '') { $err = 'Please fill in what should change and how it can be checked.'; }
    elseif ($kind === 'challenge' && $ref === '') { $err = 'Please give the reference of the decision you are challenging.'; }
    else {
      $ip = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . 'fairness-inbox'); $now = time();
      $r = is_file($RATE) ? (json_decode((string)file_get_contents($RATE), true) ?: []) : [];
      foreach ($r as $k => $v) { $r[$k] = array_values(array_filter($v, fn($t) => $t > $now - 3600)); if (!$r[$k]) unset($r[$k]); }
      if (count($r[$ip] ?? []) >= 5) { $err = 'That is five in an hour. Please send the rest later.'; }
      else {
        $r[$ip][] = $now; @file_put_contents($RATE, json_encode($r), LOCK_EX);
        $id = 'FT-' . gmdate('ymd') . '-' . substr(bin2hex(random_bytes(4)), 0, 5);
        $row = ['id' => $id, 'time' => gmdate('c'), 'kind' => $kind, 'ref' => $ref, 'about' => $about, 'claim' => $claim, 'source' => $source,
                'name' => $name, 'contact' => $contact, 'may_quote' => $quote];
        if (@file_put_contents($INBOX, json_encode($row, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX) === false) { $err = 'It could not be saved. Please try again later.'; }
        else {
          $sent = true;
          $to = is_file($NOTIFY) ? trim((string)file_get_contents($NOTIFY)) : '';
          if ($to !== '' && filter_var($to, FILTER_VALIDATE_EMAIL)) {   // fixed headers: nothing the visitor typed goes into them
            $body = "Submission $id\nKind: {$KINDS[$kind]}\nChallenges decision: $ref\nAbout: $about\nMay quote: " . ($quote ? 'yes' : 'no') . "\nName: $name\nContact: $contact\n\nWHAT SHOULD CHANGE\n$claim\n\nHOW IT CAN BE CHECKED\n$source\n";
            @mail($to, "Fairness Ticket submission $id", $body, "From: fairness-ticket@meow-meow.io\r\nContent-Type: text/plain; charset=UTF-8");
          }
        }
      }
    }
  }
}
$h = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
?>'''
PHP_BODY=r'''<div class="wrap">
<section><div class="eyebrow">Fairness Ticket 2026 · submissions</div>
<?php if ($sent): ?>
<h1>Received</h1>
<div class="ok"><p>Your reference is <b><?= $h($id) ?></b>. Keep it: the decision will be listed under that reference, not under your name.</p></div>
<p>It has gone privately to the author. When a decision is made it is posted on the <a href="__BASE__decisions/">decisions page</a>.</p>
<p class="note"><a href="__BASE__">Back to the ranking</a></p>
</section>
<?php else: ?>
<h1>Submit something for evaluation</h1>
<p class="lede">If the ranking is missing evidence, has a fact wrong, leaves someone out, or weighs something badly, send it here.</p>
<p><b>One rule on relevance.</b> This site makes one point: men's and women's lives should be valued equally, and an office for men, next to the Office for Women, is the ask. A submission that does not address that point directly is declined as not relevant. The author holds himself to the same rule.</p>
<p class="note"><a href="__BASE__">Back to the ranking</a> · <a href="__BASE__decisions/">Decisions so far</a></p>
</section>
<section><h2>What happens to it</h2>
<ul>
  <li>It goes privately to the author. It is not published by sending it.</li>
  <li>It is weighed by the same rule as everything on the page: can it be checked, and would the judgment be the same with the sexes swapped. Evidence that lowers a favoured score is weighed the same as evidence that raises one.</li>
  <li>The decision is posted on the <a href="__BASE__decisions/">decisions page</a>: added, not added, or still being considered. If it is added, the change shows in the <a href="__BASE__changes/">change record</a>.</li>
  <li>Reasons are published where the author chooses to publish them. The author reserves the right to post a decision without reasons.</li>
  <li>A decision not to add something can be challenged, by the person who sent it or by anyone else. Say what the decision got wrong or what it did not weigh. The challenge is weighed again and the outcome is posted under the same reference.</li>
  <li>You are not named. Your words are not quoted unless you tick the box below.</li>
</ul></section>
<section><h2>Your submission</h2>
<?php if ($err): ?><p class="err"><?= $h($err) ?></p><?php endif; ?>
<form method="post" accept-charset="utf-8">
  <div><label for="kind">What is it?</label><select id="kind" name="kind"><?php foreach ($KINDS as $k => $v): ?><option value="<?= $h($k) ?>"<?= (($_POST['kind'] ?? ($pre !== '' ? 'challenge' : '')) === $k) ? ' selected' : '' ?>><?= $h($v) ?></option><?php endforeach; ?></select></div>
  <div><label for="ref">Reference of the decision you are challenging <span class="hint">Only for a challenge. It looks like FT-261129-ab12c and is shown on the decisions page.</span></label><input type="text" id="ref" name="ref" maxlength="40" value="<?= $h($_POST['ref'] ?? $pre) ?>"></div>
  <div><label for="about">Who or what is it about? <span class="hint">A person, a party, a dimension, or a sentence on the page.</span></label><input type="text" id="about" name="about" maxlength="200" value="<?= $h($_POST['about'] ?? '') ?>"></div>
  <div><label for="claim">What should change, and why? (required)</label><textarea id="claim" name="claim" required maxlength="6000"><?= $h($_POST['claim'] ?? '') ?></textarea></div>
  <div><label for="source">How can it be checked? (required) <span class="hint">Links to a vote, a transcript, a policy, a report. If it is something you saw first-hand, say so and say when and where.</span></label><textarea id="source" name="source" required maxlength="3000"><?= $h($_POST['source'] ?? '') ?></textarea></div>
  <div><label for="name">Your name (optional)</label><input type="text" id="name" name="name" maxlength="120" value="<?= $h($_POST['name'] ?? '') ?>"></div>
  <div><label for="contact">A way to reach you (optional) <span class="hint">Only if you want a reply or are willing to be asked a question.</span></label><input type="text" id="contact" name="contact" maxlength="200" value="<?= $h($_POST['contact'] ?? '') ?>"></div>
  <div class="check"><input type="checkbox" id="quote" name="quote"<?= isset($_POST['quote']) ? ' checked' : '' ?>><label for="quote">My words may be quoted on the decisions page, without my name.</label></div>
  <div class="hp" aria-hidden="true"><label for="website">Leave empty</label><input type="text" id="website" name="website" tabindex="-1" autocomplete="off"></div>
  <button type="submit">Send to the author</button>
</form>
<p class="note">What is kept: what you type here, the time, and a scrambled form of your network address used only to limit floods. It is stored privately on this site's server and read by the author and the AI model that helps maintain the page.</p>
</section>
<?php endif; ?>
</div>'''
sub=page('Fairness Ticket submissions','Send evidence, corrections or arguments for the Fairness Ticket ranking to be evaluated.',BASE+'submit/',PHP_BODY.replace('__BASE__',BASE))
sub=sub.replace('</head>',form_css+'</head>',1)
(HERE/'submit'/'index.php').write_text(PHP_HEAD+sub)

dec=json.loads((HERE/'decisions-data.json').read_text())
CH={'considering':'Being weighed again','stands':'Decision stands','changed':'Decision changed'}
LAB={'added':('Added','up'),'not added':('Not added','down'),'considering':('Still being considered','')}
b=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · decisions</div><h1>Decisions on submissions</h1>',
 '<p class="lede">Anyone can send evidence, a correction or an argument. Each one is weighed by the author, and the decision is listed here under its reference.</p>',
 f'<p class="note"><a href="{BASE}">Back to the ranking</a> · <a href="{BASE}submit/">Submit something</a> · <a href="{BASE}changes/">Change record</a></p></section>',
 '<section><h2>How to read this page</h2><ul><li><b>Added</b> means the ranking changed because of it; the version it entered is linked.</li><li><b>Not added</b> means it was weighed and the ranking was left as it is.</li><li><b>Still being considered</b> means no decision yet.</li><li>Reasons are shown where the author has chosen to publish them. A decision posted without reasons is still a decision. The author reserves that right.</li><li><b>Any "not added" decision can be challenged</b>, by the person who sent it or by anyone else, using the link under it. Each challenge and its outcome are listed under the same reference, so a reversal is as visible as the first decision.</li><li>Submitters are not named. Their words appear only if they agreed to be quoted.</li></ul></section>',
 '<section><h2>Decisions</h2>']
if not dec: b.append('<p>No submissions have been decided yet. This page will list each one as it is decided, newest first.</p>')
for d in dec:
    lab,cls=LAB[d['decision']]
    b.append(f'<div class="party ind"><h3>{E(d["id"])} <span class="n">received {E(d["received"])}'+(f', decided {E(d["decided"])}' if d.get('decided') else '')+f'</span></h3><p><span class="pill {cls}">{lab}</span>'+(f' · entered in <a href="{BASE}changes/#v{E(d["version"])}">version {E(d["version"])}</a>' if d.get('version') else '')+f'</p><p><b>What was submitted.</b> {E(d["summary"])}</p>'+(f'<blockquote>{E(d["quote"])}</blockquote>' if d.get('quote') else '')+(f'<p><b>Reasons.</b> {E(d["reasons"])}</p>' if d.get('reasons') else ('<p class="note">Reasons not published.</p>' if d['decision']!='considering' else ''))
      +''.join(f'<p><b>Challenge {E(ch.get("id",""))}</b>, received {E(ch["received"])}: <span class="pill">{CH[ch["outcome"]]}</span>'+(f' {E(ch["reasons"])}' if ch.get('reasons') else (' <span class="note">Reasons not published.</span>' if ch['outcome']!='considering' else ''))+'</p>' for ch in d.get('challenges',[]))
      +(f'<p class="note"><a href="{BASE}submit/?challenge={E(d["id"])}">Challenge this decision</a></p>' if d['decision']=='not added' else '')+'</div>')
b.append('</section></div>')
dp=page('Fairness Ticket decisions','Decisions on evidence and corrections submitted to the Fairness Ticket ranking.',BASE+'decisions/','\n'.join(b))
dp=dp.replace('</head>',form_css+'<style>blockquote{margin:0;padding:.7rem 1rem;border-left:4px solid var(--muted);background:var(--surface);max-width:68ch;font-style:italic}</style></head>',1)
(HERE/'decisions'/'index.html').write_text(dp)
print('built submit/ and decisions/ with', len(dec), 'decision(s)')

# ---------------------------------------------------------------- try it yourself
# Party dimension scores are read from the party table in index.html, so this page cannot drift from the ranking.
DIMS = [
 ('Push toward equal value of lives', 'Equal value', 3, "Measured against today's default, which treats women as the only victims: does this party move the system toward counting men too?"),
 ('One standard for both sexes', 'One standard', 3, 'The same conduct gets the same judgment whoever does it. Women held accountable as full agents; messaging addressed to everyone.'),
 ('Men in crisis: help as help', 'Men in crisis', 2, 'Services, roles or funding that support men directly, not only perpetrator programs.'),
 ('Fair process', 'Fair process', 2, 'Natural justice in family law, complaints and the party\'s treatment of its own accused members. Room to dissent.'),
 ('Power answerable to citizens', 'Answerable', 2, 'Citizens can see, criticise and repeal what government does: referenda, free political speech, transparency.'),
 ('Conduct integrity', 'Conduct', 1, 'Record on expenses, donations and disclosure.'),
]
ROSTER = [  # name, role, colour class, party row in the table, personal adjustment, reason for the adjustment
 ('Jordon Steele-John','Greens senator, Western Australia','grn','Jordon Steele-John, own record',1.5,'Publicly contradicted his own leader over a leave of absence he says he never agreed to.'),
 ('Tyron Whitten','One Nation senator, Western Australia','on','One Nation',0.8,'Asked for an office for men by name five times in 2026.'),
 ('Sean Bell','One Nation senator, New South Wales','on','One Nation',0.3,'Said an opponent deserves due process.'),
 ('Barnaby Joyce','One Nation member for New England','on','One Nation',0.3,'Voted against his own party 28 times as a Nationals senator.'),
 ('Pauline Hanson, Malcolm Roberts, David Farley','One Nation','on','One Nation',0,''),
 ('Leah Blyth','One Nation senator, South Australia','on','One Nation',-0.3,'Said she was "not completely across" her new party\'s policies.'),
 ('Pat Conaghan','Nationals member for Cowper','nat','Nationals',1.0,'Voted against his party on the gambling advertising bill.'),
 ("Llew O'Brien",'Coalition member for Wide Bay','nat','Nationals',1.0,'Shadow Special Envoy for Men and Boys.'),
 ('David Pocock','Independent senator, Australian Capital Territory','ind','David Pocock',0,''),
 ('Community independents','Haines, Wilkie, Chaney, Ryan, Scamps, Boele, Spender, Steggall','ind','Community independents',0,''),
 ('Jacqui Lambie','Senator, Tasmania','ind','Jacqui Lambie',0,''),
 ('Andrew Wallace','Liberal member for Fisher','lib','Liberals',1.0,'Voted against his party on the gambling advertising bill.'),
 ('All other Nationals','','nat','Nationals',0,''),
 ('All other Liberals','','lib','Liberals',0,''),
 ('Nick McKim','Greens senator, Tasmania','grn','Greens',1.0,'Asked publicly for natural justice for Steele-John.'),
 ('Dan Repacholi','Labor member for Hunter','alp','Labor',0.5,"Put men's health in Labor's platform (+1.5); stayed away from the action to end male suicide (-1.0)."),
 ('All other Greens','','grn','Greens',0,''),
 ('All other Labor','','alp','Labor',0,''),
 ('David Shoebridge','Greens leader','grn','Greens',-0.7,'Announced a leave of absence Steele-John says he never agreed to.'),
]
tbl=cur11[cur11.index('<h3>Party scores</h3>'):]; tbl=tbl[:tbl.index('</table>')]
PARTIES=[(html.unescape(n),[int(x) for x in re.findall(r'<td class="n">(\d+)</td>',rest)]) for n,rest in re.findall(r'<tr><td class="t">(.*?)</td>(.*?)</tr>',tbl)]
assert len(PARTIES)==9 and all(len(v)==6 for _,v in PARTIES), PARTIES
pmap=dict(PARTIES); Wd=[d[2] for d in DIMS]
shown=dict(scores('v11/index.html'))
for n,r,c_,pk,adj,why in ROSTER:   # the default weights must reproduce the published ranking exactly
    v=sum(a*b for a,b in zip(pmap[pk],Wd))/sum(Wd)+adj
    assert abs(round(v+1e-9,1)-shown[n])<0.051, (n,v,shown[n])
DATA={'version':'11','date':'30 November 2026','source':BASE,
      'dimensions':[{'name':a,'short':b,'weight':w,'means':m} for a,b,w,m in DIMS],
      'parties':[{'name':n,'scores':v} for n,v in PARTIES],
      'people':[{'name':n,'role':r,'colour':c_,'party':pk,'adjustment':adj,'reason':why} for n,r,c_,pk,adj,why in ROSTER]}
(HERE/'data-v11.json').write_text(json.dumps(DATA,indent=1,ensure_ascii=False))
TRY_CSS='''<style>
.ctl{display:grid;grid-template-columns:minmax(0,1fr) 9rem 2.2rem;gap:.25rem .8rem;align-items:center;padding:.55rem 0;border-bottom:1px solid var(--line)}
.ctl label{font-weight:600}.ctl small{grid-column:1 / -1;color:var(--muted);font-size:.84rem}
.ctl output{font-family:var(--mono);text-align:right}
input[type=range]{width:100%;accent-color:var(--accent)}
.btns{display:flex;flex-wrap:wrap;gap:.5rem}
button{font:inherit;font-weight:600;background:var(--surface);color:var(--fg);border:1px solid var(--fg);padding:.5rem .9rem;cursor:pointer}
button.primary{background:var(--accent);color:var(--bg);border-color:var(--accent)}
button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
td input[type=number]{width:3.4rem;font:inherit;font-family:var(--mono);background:var(--bg);color:var(--fg);border:1px solid var(--line);padding:.2rem .3rem;text-align:right}
.mv{font-family:var(--mono);font-size:.78rem;color:var(--muted)}.mv.up{color:var(--grn)}.mv.down{color:var(--alp)}
.sum{background:var(--accent-soft);border-left:6px solid var(--accent);padding:.8rem 1rem}
.check{display:flex;gap:.6rem;align-items:center}
#link{width:100%;box-sizing:border-box;font:inherit;font-family:var(--mono);font-size:.8rem;background:var(--surface);color:var(--fg);border:1px solid var(--line);padding:.45rem .6rem}
@media (max-width:560px){.ctl{grid-template-columns:minmax(0,1fr) 2.2rem}.ctl input[type=range]{grid-column:1 / -1;grid-row:2}.ctl small{grid-row:3}}
</style>'''
TRY_BODY=r'''<div class="wrap">
<section><div class="eyebrow">Fairness Ticket 2026 · your own weights</div>
<h1>Change the rule and see what happens</h1>
<p class="lede">The ranking is one set of scores multiplied by one set of weights. Both are choices. Change either and the order below changes as you do it.</p>
<p class="note"><a href="__BASE__">Back to the ranking</a> · <a href="__BASE__data.json">The scores as a data file</a> · <a href="__BASE__faq/">Questions</a> · <a href="__REPO__">The code</a> · <a href="__BASE__submit/">Send in what you find</a></p>
</section>

<section><h2>1. How much should each thing count?</h2>
<p class="how"><b>How to read this:</b> each slider is a weight from 0 to 5. A weight of 0 removes that dimension. Only the proportions matter: all sixes gives the same order as all ones. The page's own weights are 3, 3, 2, 2, 2, 1.</p>
<p class="note">Optional, before you move anything: which single weight do you think would have to change to move the bottom of the list?</p>
<div id="weights"></div>
<div class="check"><input type="checkbox" id="adj" checked><label for="adj">Count personal adjustments, such as voting against one's own party for fairness</label></div>
<div class="btns"><button type="button" id="p-page">The page's weights</button><button type="button" id="p-equal">Every dimension equal</button><button type="button" id="p-reset">Undo all my changes</button></div>
</section>

<section><h2>2. Your order</h2>
<div class="sum" id="sum" aria-live="polite"></div>
<p class="how"><b>How to read this:</b> score is out of 10, higher is better. The small label on each row says how far it moved from the page's order: "up 2" means two places higher.</p>
<div class="ballot" id="ballot"></div>
</section>

<section><h2>3. Disagree with a score?</h2>
<p>The weights are only half of it. Each party's score on each dimension is a judgment from the evidence on the main page. If you think one is wrong, change it here and watch what it does.</p>
<p class="how"><b>How to read this:</b> each cell is a score from 0 to 10, higher is better. 5 means no evidence either way. Steele-John has his own row because he is scored on his own record.</p>
<div class="tw"><table id="scores"></table></div>
</section>

<section><h2>4. Keep it, or send it in</h2>
<p>This link holds your weights and any scores you changed. Anyone who opens it sees your order.</p>
<input id="link" type="text" readonly aria-label="Link to your version">
<div class="btns"><button type="button" class="primary" id="copy">Copy the link</button><span id="copied" class="note" aria-live="polite"></span></div>
<p>If your version rests on evidence the page does not have, or you think a weight is plainly wrong, <a href="__BASE__submit/">submit it for evaluation</a> and paste the link. The decision is posted either way.</p>
<p class="note">Nothing you do here is recorded or sent anywhere. It all happens in your browser. Scores are version __VER__ of the ranking, __DATE__.</p>
</section>
</div>
<script>
const D = __DATA__;
const W0 = D.dimensions.map(d => d.weight), S0 = D.parties.map(p => p.scores.slice());
let W = W0.slice(), S = S0.map(r => r.slice()), useAdj = true;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function rank(w, s, adj) {
  const tot = w.reduce((a, b) => a + b, 0);
  if (!tot) return null;
  const ps = {}; D.parties.forEach((p, i) => ps[p.name] = s[i].reduce((a, v, k) => a + v * w[k], 0) / tot);
  return D.people.map((p, i) => ({p, i, sc: Math.max(0, Math.min(10, ps[p.party] + (adj ? p.adjustment : 0)))}))
          .sort((a, b) => (Math.round(b.sc * 10) - Math.round(a.sc * 10)) || (a.i - b.i));
}
const base = rank(W0, S0, true), basePos = {}; base.forEach((r, k) => basePos[r.p.name] = k);
function draw() {
  const r = rank(W, S, useAdj);
  if (!r) { $('ballot').innerHTML = ''; $('sum').textContent = 'Every weight is zero, so there is nothing to rank by. Raise at least one.'; return; }
  let moved = 0;
  $('ballot').innerHTML = r.map((x, k) => {
    const d = basePos[x.p.name] - k; if (d) moved++;
    const mv = d > 0 ? `<span class="mv up">up ${d}</span>` : d < 0 ? `<span class="mv down">down ${-d}</span>` : `<span class="mv">same place</span>`;
    return `<div class="row ${x.p.colour}"><div class="box">${k + 1}</div><div class="who"><b>${esc(x.p.name)}</b>${x.p.role ? `<span>${esc(x.p.role)}</span>` : ''}</div><div class="bar"><i style="width:${Math.round(x.sc * 10)}%"></i></div><div class="sc">${x.sc.toFixed(1)}</div><div class="why">${mv}${useAdj && x.p.adjustment ? ` · personal adjustment ${x.p.adjustment > 0 ? '+' : ''}${x.p.adjustment}: ${esc(x.p.reason)}` : ''}</div></div>`;
  }).join('');
  const same = moved === 0;
  $('sum').innerHTML = `<b>First:</b> ${esc(r[0].p.name)}. <b>Last:</b> ${esc(r[r.length - 1].p.name)}. ` + (same ? 'This is the page\'s own order.' : `${moved} of ${r.length} rows have moved from the page's order.`);
  const st = state(); const url = location.href.split('#')[0] + (st ? '#' + st : '');
  $('link').value = url; try { history.replaceState(null, '', st ? '#' + st : location.pathname); } catch (e) {}
}
const enc = v => v === 10 ? 'a' : String(v), dec = c => c === 'a' ? 10 : parseInt(c, 10);
function state() {
  const parts = [];
  if (W.join() !== W0.join()) parts.push('w=' + W.join(''));
  if (!useAdj) parts.push('a=0');
  if (S.flat().join() !== S0.flat().join()) parts.push('s=' + S.flat().map(enc).join(''));
  return parts.join('&');
}
function load() {
  const h = location.hash.slice(1); if (!h) return;
  h.split('&').forEach(kv => { const [k, v] = kv.split('=');
    if (k === 'w' && /^[0-5]{6}$/.test(v)) W = v.split('').map(Number);
    if (k === 'a' && v === '0') useAdj = false;
    if (k === 's' && new RegExp('^[0-9a]{' + S0.flat().length + '}$').test(v)) S = S0.map((r, i) => r.map((_, j) => dec(v[i * r.length + j])));
  });
}
function controls() {
  $('weights').innerHTML = D.dimensions.map((d, k) => `<div class="ctl"><label for="w${k}">${esc(d.name)}</label><input type="range" id="w${k}" min="0" max="5" step="1" value="${W[k]}"><output id="o${k}" for="w${k}">${W[k]}</output><small>${esc(d.means)}</small></div>`).join('');
  D.dimensions.forEach((d, k) => $('w' + k).addEventListener('input', e => { W[k] = +e.target.value; $('o' + k).textContent = W[k]; draw(); }));
  $('scores').innerHTML = '<tr><th>Party or block</th>' + D.dimensions.map(d => `<th class="n">${esc(d.short)}</th>`).join('') + '</tr>' +
    D.parties.map((p, i) => `<tr><td class="t">${esc(p.name)}</td>` + p.scores.map((_, j) => `<td class="n"><input type="number" id="s${i}_${j}" min="0" max="10" step="1" value="${S[i][j]}" aria-label="${esc(p.name)}: ${esc(D.dimensions[j].name)}"></td>`).join('') + '</tr>').join('');
  D.parties.forEach((p, i) => p.scores.forEach((_, j) => $(`s${i}_${j}`).addEventListener('input', e => { const v = Math.round(+e.target.value); if (v >= 0 && v <= 10) { S[i][j] = v; draw(); } })));
  $('adj').checked = useAdj;
}
$('adj').addEventListener('change', e => { useAdj = e.target.checked; draw(); });
$('p-page').addEventListener('click', () => { W = W0.slice(); controls(); draw(); });
$('p-equal').addEventListener('click', () => { W = W0.map(() => 1); controls(); draw(); });
$('p-reset').addEventListener('click', () => { W = W0.slice(); S = S0.map(r => r.slice()); useAdj = true; controls(); draw(); });
$('copy').addEventListener('click', () => { const v = $('link').value;
  (navigator.clipboard ? navigator.clipboard.writeText(v) : Promise.reject()).then(() => $('copied').textContent = 'Copied.', () => { $('link').focus(); $('link').select(); $('copied').textContent = 'Select the link above and copy it.'; }); });
load(); controls(); draw();
</script>'''
tp=page('Fairness Ticket: your own weights','Change the weights and scores behind the Fairness Ticket ranking and see how the order changes.',BASE+'try/',
        TRY_BODY.replace('__BASE__',BASE).replace('__REPO__',REPO).replace('__VER__',DATA['version']).replace('__DATE__',DATA['date']).replace('__DATA__',json.dumps(DATA,ensure_ascii=False).replace('</','<\\/')))
tp=tp.replace('</head>',TRY_CSS+'</head>',1)
(HERE/'try'/'index.html').write_text(archived(tp,'This page changes the weights and scores of version 11, which ranked by party on six dimensions. The current page counts recorded acts instead.'))
print('built try/ and data.json from', len(PARTIES), 'party rows; default weights reproduce the published ranking')

# ---------------------------------------------------------------- questions people ask
# (id, question, [paragraphs]). Paragraphs are HTML. Keep answers short and link to where the evidence is.
FAQ = [
 ('random', 'The order looks random. A Greens senator, then One Nation, then independents. What is going on?',
  ['It is one rule applied to everyone, and the rule is not left or right. Read <a href="'+BASE+'#rule">the rule</a> first, then the order.',
   'The same party holds first place and last place. That alone rules out a ranking for or against any side.']),
 ('centrist', 'The author calls this radical centrism. What is that, and why do its choices look like garbage from the outside?',
  ['The term is not in common use, and other people may mean something different by it or file this position under another name. This is what the author means by it. The definition below is the one that applies everywhere on these pages, and like everything else here it can be <a href="'+BASE+'submit/">challenged</a>.',
   'Most people place politics on one line, left to right. A party is a bundle: if you know where it sits on the line, you can guess its position on almost everything. Most voters pick a bundle.',
   'A radical centrist does not pick a bundle. Each question is decided separately, on the evidence, and the answer is taken from whichever side has it right. "Radical" means willing to ask for change at the root of a system. "Centrist" here does not mean moderate, lukewarm, or halfway between two sides. A radical centrist can hold a strong position on every question. What they do not hold is a side.',
   'Seen from the left-to-right line, that produces choices that jump about: agreeing with the Greens on one vote and with One Nation on the next. It looks like someone with no principles. It is the reverse. The choices are scattered along the line everyone is watching, and perfectly straight along a line they are not: the rule.',
   'Picture points that lie in a straight row. Look at them from the side and you see the row. Look at them end-on, along a different direction, and they seem to land anywhere. Nothing about the points changed. You were measuring along the wrong direction.',
   'There is a test that tells the two apart. If the choices were random, nothing would predict the next one. Here, something does. Do not ask which party the author agreed with last. Ask what the rule says about the next question. That will tell you where the author lands, including the times it is uncomfortable. <a href="'+BASE+'changes/">The change record</a> shows it happening: the party placed first on one test was marked down the moment its vote failed the rule.',
   'So the odd-looking actions are expected and consistent. A position like this will regularly put a person beside people they have opposed, and against people they usually agree with. That is what applying one standard looks like.']),
 ('joyce', 'The author once stood for election against Barnaby Joyce, and now ranks him near the top. Is that not a contradiction?',
  ['Someone pointed this out, and it is true. The author ran against Barnaby Joyce as the Science Party candidate at the 2017 New England by-election, which Joyce won. It is on the public record: <a href="https://results.aec.gov.au/21364/Website/HouseDivisionPage-21364-135.htm">Australian Electoral Commission results</a>, and <a href="https://en.wikipedia.org/wiki/2017_New_England_by-election">the by-election\'s Wikipedia page</a>. On this page Joyce sits in the top four.',
   'They disagree on most things. The one thing they share is the thing this ranking rewards most in a person: voting against your own side when it matters. Joyce did it 28 times as a Nationals senator. The author\'s first instruction for this ranking was that acting against your own party for fairness should count above almost everything else.',
   'A rule that ignores left and right will sometimes put you next to someone you campaigned against. That is the rule working. Joyce\'s credit for it is kept small, three-tenths of a point, because those votes were not about fairness between men and women.']),
 ('onenation', 'Is this a One Nation page?',
  ['No. The author prefers no party. One Nation scores well on two things, saying men can be victims and asking for an office for men, and badly on others. It lost points in version 3 for voting for the defence bill.',
   'The page\'s own finding is that <a href="'+BASE+'#preference">no party passes every time</a>.']),
 ('racist', 'Is Meow a dumb racist?',
  ['No. But the page exists so that nobody has to take that on trust.',
   'On racist: this ranking measures one thing, and race is not it. One Nation\'s record on immigration and on Muslim Australians is real. Nothing here scores it, and nothing here excuses it. The author does not share many of One Nation\'s views and has said so. Placing a party high on one test is not adopting the rest of its platform, any more than placing a Greens senator first makes the author a Green.',
   'Racist policies harm people, and men are among the people they harm. The author recognises that. The decision to put this one issue first is, in the end, rooted in helping himself first, and the rule behind it is the one given on every flight: put on your own oxygen mask before attending to others. The author sees the cost of that choice and stands by it.',
   'If One Nation\'s record on race rules the party out for you, that is a legitimate way to weigh things. It is a dimension this page does not have. You can <a href="'+BASE+'submit/">argue that it should</a>, and the answer will be posted either way.',
   'On dumb: the working is all here. The sources, the weights, every revision, and the mistakes, including the ones the AI made and the ones that went against the author. Find the error and <a href="'+BASE+'submit/">send it in</a>.']),
 ('women', 'Is this against women, or against feminism?',
  ['No. The outcome the page is after is equality between men and women. It says in terms that women are the larger group harmed on every survey measure and that funding should reflect that, that nothing women have won should be rolled back, and that a threat against women is exactly as indefensible as a threat against men. See <a href="'+BASE+'#after">what this page is after</a>.',
   'What it asks for is an office for men standing next to the Office for Women, not in place of it and not against it.']),
 ('worse', 'Is it saying men have it worse?',
  ['No. It says men are also harmed, in numbers the Bureau of Statistics has measured, and that almost nothing is built for them. Both things are true at once: women are harmed more often by partners, and about 1.5 million men have been harmed too. The rule asks for proportion with a floor for every group: neither equal nor nothing.']),
 ('ai', 'The count was drafted by an AI. Why should anyone trust it?',
  ['You should not take it on trust. The page says <a href="'+BASE+'#record">where the AI leaned</a> while building it, with the evidence, and that <a href="'+BASE+'#calibration">its calibration has not been checked</a>.',
   'Two things let you check instead of trust. Every act counted is listed with its source, or marked as needing one. And <a href="'+REPO+'">all the code and data are public</a>.']),
 ('wrong', 'I think something is counted wrongly. What can I do?',
  ['<a href="'+BASE+'submit/">Send it in</a>, with what should change and how it can be checked. The decision is posted on the <a href="'+BASE+'decisions/">decisions page</a> whichever way it goes, and a decision not to add something can be challenged by anyone.',
   'Evidence is applied the same whoever it raises or lowers.']),
 ('reasons', 'Why might a decision be posted without reasons?',
  ['The author reserves that right and says so up front. A decision without reasons is still listed, still dated, and can still be challenged.']),
 ('vote', 'Is this telling me how to vote?',
  ['No. It shows one person\'s working. If you care about the same thing and weigh it differently, <a href="'+BASE+'try/">set your own weights</a> and you will get your own order. A Senate ballot filled in below the line ranks people, not parties, which suits a position that cuts across them.']),
 ('change', 'The scores have changed since I last looked. Why?',
  ['They change when the evidence does. Every published version is kept, and <a href="'+BASE+'changes/">the change record</a> lists each change, the reason, and what was said at the time.']),
]

# Questions drawn from public comments on the author's posts. Reworded and grouped; nobody is named or quoted.
FAQ_COMMENTS = [
 ('stunt', 'One Nation is only doing this for votes. It is a stunt.',
  ['That may be true. Motive cannot be measured, so this page does not try. It scores what was done: a One Nation senator asked for an office for men five times in 2026, on the record.',
   'If nothing follows, the score falls. It already has once: the party lost points for <a href="'+BASE+'#laws">voting for the defence bill</a>. A party that is posing can still put a question on the table that the others then have to answer.']),
 ('nopolicy', 'One Nation has no actual policy on men\'s mental health.',
  ['This page could not confirm that an office for men is formal party policy and not one senator\'s campaign, and <a href="'+BASE+'#limits">says so</a>. That is why the party scores 7 on helping men in crisis and not higher. If you can show the policy exists, or that it does not, <a href="'+BASE+'submit/">send it in</a>.']),
 ('already', 'Male suicide already has a national response. Why set it against women killed by partners?',
  ['It does have one: a national suicide prevention office, a men\'s health strategy, and since 2025 an envoy for men\'s health. The page credits Labor for that; it is Labor\'s best score.',
   'What does not exist is a body whose job is to look at family law, family violence policy, education and the rest for their effect on men, the way the Office for Women does for women. And the national framework on family violence leaves men out of its title and its targets.',
   'The page does not set one group\'s deaths against another\'s. It asks that both be counted and both be answered, in proportion.']),
 ('compare', 'A suicide is not the same as a murder. Why compare them?',
  ['They are not the same, and the page does not say they are. A murder is done to someone. The point is narrower: both are deaths a well-run system could reduce, one gets a running count, vigils and a national plan, and the other gets far less attention for many times the number. Asking why is not ranking the tragedies.']),
 ('patriarchy', 'Is the real cause not that men are taught never to ask for help?',
  ['That may be part of it. It is one explanation among several, and it puts the whole cause inside men. Separation, losing contact with children, money, and how the system treats a man who does ask are others. Nobody has settled which matter most, and finding out is the kind of work an office for men would exist to do.']),
 ('healthcare', 'Men already get priority in health care.',
  ['The page makes no claim either way about health care in general. Its claims are specific: about 1.5 million men have experienced violence or abuse from a partner and almost no specialist services exist for them, and the national family violence plan does not count them. Those can be checked in <a href="'+BASE+'#rule">the section on what is measured</a>.']),
 ('twoway', 'Hanson has said terrible things about violence against women. How can the party rank so high?',
  ['Those remarks are on the page and they cost the party points. Calling paid domestic violence leave a "holiday" fails the same test the page applies to everyone: one standard for both sexes. It is why One Nation scores 6 on that measure and not higher. The party ranks where it does on the rest of its record, and the scores are all <a href="'+BASE+'#model">shown</a>.']),
 ('whathappened', 'What happened to the author? He used to be on the left. Has he become a right-wing grifter, or been hacked?',
  ['Neither. The method has not changed. Decide each question on its evidence and hold every side to one standard: that is the whole of it, and it is explained under <a href="#centrist">radical centrism</a>.',
   'What changed is that on this one issue, the side he usually agrees with failed the test and a party he mostly disagrees with passed part of it. A grifter does not mark down the party he is supposed to be selling, credit its opponents where they earned it, and publish his own mistakes. <a href="'+BASE+'changes/">The record</a> shows all three.']),
 ('speech', 'If you oppose the online safety law, are you in favour of revenge porn and children being bullied?',
  ['No. The objection is narrow. The law fines platforms heavily for what they leave up and nothing for the lawful speech they take down, and nobody is required to count the removals. The fix the author proposes leaves every protection in place: say why something was removed, count it, and weigh wrongful removals. See <a href="'+BASE+'#laws">the two new laws</a>.']),
 ('limits', 'Free speech has always had limits, and Australia has no constitutional right to it anyway.',
  ['Both true. Australia has only an implied freedom of political communication, which is exactly why what Parliament writes into a law matters so much. The page does not argue for no limits. It argues that whoever sets the limits should be answerable: the decisions visible, the mistakes counted, and a way to contest them.']),
 ('nobetter', 'One Nation and the Liberals will not protect free speech either.',
  ['The page agrees. One Nation voted for the defence bill with its secret zones and no exception for journalists. The Liberals voted for that and for the hate speech laws. <a href="'+BASE+'#preference">No party passes every time</a>, and the table shows how each one voted.']),
 ('words', 'Is this built on what politicians say, or on how they vote?',
  ['Both, and the gap between the two is the basis of the whole argument. The Greens are the case. Their justice policy asserts the right to a fair hearing. When that was tested on their own senator, Jordon Steele-John, the leader announced his leave within two days of a letter becoming public, over matters the party had already examined and found not substantiated. The author\'s view is that this is not fair: a party that calls out its opponents for failing a standard is guilty of failing it itself. The facts are on <a href="'+BASE+'steele-john/">the Steele-John page</a>.',
   'Which scores rest on votes: the defence bill, the Digital Duty of Care bill, the hate speech laws, Labor\'s 2023 family law changes, and every floor-crossing credited to a named person.',
   'Which rest on things done without a vote: the $217.6 million package and who it names, the envoys for men\'s health, the Greens\' handling of their senator, the 2019 family law inquiry.',
   'Which rest on words: published party policy, ministers\' statements, and speeches, including the One Nation senator\'s calls for an office for men. One Nation has never held government, so most of what it scores on is words, and of its two votes counted here, one went against the rule and cost it points. The <a href="'+BASE+'#evidence">evidence section</a> says what each score stands on.']),
 ('whysay', 'Why won\'t the author say what happened?',
  ['"Because I don\'t think it will help anyone. I can support this with evidence, but I am not going to. If you don\'t accept that, go fuck yourself."']),
 ('objective', 'The author is a man. He is not objective about this.',
  ['Correct. Neither is anyone else. The author has said in terms that this is not objective: it is one man\'s account of his own vote, and the decision is rooted in helping himself first.',
   'Having a stake in something does not make an argument about it wrong. To show it is wrong, name the step that fails and <a href="'+BASE+'submit/">send it in</a>.']),
 ('whynotgreens', 'Why not work for this inside the Greens? Their policy comes up from the members.',
  ['The author finds this the hardest part. The Greens are the whole problem inside a single party: the senator ranked first on this page and the leader ranked last belong to the same party.',
   'All that is known is what happened: what the party did, and when. It is on <a href="'+BASE+'steele-john/">the Steele-John page</a>. Why it happened is not known. If anyone has an explanation, they are welcome to <a href="'+BASE+'submit/">submit the evidence</a>. Until then there is a hole. A hole is evidence of something, and not of other things. That is all this page says about it.']),
 ('sides', 'In the comments the author was asked which side he is on over gender identity. Where does he stand?',
  ['What he has to say about trans and intersex people is on the ranking, under <a href="'+BASE+'#after">who this includes</a>. This page is about one thing, and that is not it.']),
]

FAQ_OFF = {'centrist','joyce','racist','whathappened','whysay','whynotgreens','sides','speech','limits','nobetter','random','onenation','stunt','nopolicy','already','twoway','words','vote','change'}
FAQ_OLD = [x for x in FAQ+FAQ_COMMENTS if x[0] in FAQ_OFF]
FAQ = [x for x in FAQ if x[0] not in FAQ_OFF]; FAQ_COMMENTS = [x for x in FAQ_COMMENTS if x[0] not in FAQ_OFF]
NR = ["It's not relevant."]
FAQ_COMMENTS += [('author', "What happened to the author? Why won't he say?", NR)] + [(i,q,NR) for i,q,_ in FAQ_OLD if i in ('centrist','racist','whynotgreens')]
ob=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · questions · archived</div><h1>Archived questions</h1><p class="lede">Questions and answers that were on the questions page until 30 November 2026. They do not address the point of the ranking directly.</p></section>']
for i,q,ps_ in FAQ_OLD:
    ob.append(f'<section id="{i}"><h2>{E(q)}</h2>'+''.join(f'<p>{x}</p>' for x in ps_)+'</section>')
ob.append('<footer>This page is archived and is no longer being added to.</footer></div>')
op=page('Fairness Ticket: archived questions','Archived questions from the Fairness Ticket questions page.',BASE+'faq/archive/','\n'.join(ob)).replace('href="#centrist"','href="'+BASE+'faq/archive/#centrist"')
(HERE/'faq'/'archive').mkdir(exist_ok=True)
(HERE/'faq'/'archive'/'index.html').write_text(archived(op,'These questions were removed from the questions page on 30 November 2026.'))
fb=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · questions</div><h1>Questions people ask</h1>',
 '<p class="lede">Short answers to the things this page gets asked.</p>',
 f'<p class="note"><a href="{BASE}">Back to the ranking</a> · <a href="{BASE}submit/">Submit evidence or a correction</a></p>',
 '<ul>'+''.join(f'<li><a href="#{i}">{E(q)}</a></li>' for i,q,_ in FAQ)+'</ul><p><b>Raised in the comments</b></p><ul>'+''.join(f'<li><a href="#{i}">{E(q)}</a></li>' for i,q,_ in FAQ_COMMENTS)+'</ul></section>']
for i,q,ps_ in FAQ:
    fb.append(f'<section id="{i}"><h2>{E(q)}</h2>'+''.join(f'<p>{x}</p>' for x in ps_)+'</section>')
fb.append('<section id="from-comments"><h2>Raised in the comments</h2><p>The questions below come from public comments on the author\'s posts in November 2026: about 300 comments on four posts, and a second read of about 200 comments on twelve posts. They have been reworded and grouped by how often they came up. Nobody is named and nobody is quoted. Several of them are objections, stated as the objector would put them.</p></section>')
for i,q,ps_ in FAQ_COMMENTS:
    fb.append(f'<section id="{i}"><h2>{E(q)}</h2>'+''.join(f'<p>{x}</p>' for x in ps_)+'</section>')
fb.append(f'<footer>Have a question that is not here? <a href="{BASE}submit/">Send it in</a>.</footer></div>')
(HERE/'faq'/'index.html').write_text(page('Fairness Ticket questions','Questions and answers about the Fairness Ticket ranking, including what radical centrism is and why its choices look random.',BASE+'faq/','\n'.join(fb)))
print('built faq/ with', len(FAQ)+len(FAQ_COMMENTS), 'questions')

# ---------------------------------------------------------------- positions on other questions
# Each entry: id, question, status, the author's position (close to the author's own words), reasoning steps,
# and a list of challenges: (who, date, [paragraphs of HTML], outcome or None while the author has not replied).
POSITIONS = [
 {'id':'one-nation-racist', 'q':'Is One Nation a racist party?', 'status':'Changed after a challenge, 29 November 2026',
  'now':['Racism is not acceptable.',
         'On Pauline Hanson\'s own actions, the claim is supported. Two courts found that what she posted was unlawful racial vilification, and I accept that.',
         'That finding is about one person\'s conduct. It does not show that the party is racist or that the people who vote for it are, and "Australian citizens first" is not in itself a claim about race.',
         'The label is still used too easily, as a way to dismiss voters without answering what they are voting for. That part I keep.',
         'Nothing here justifies what she said. It was wrong, and I accept the finding of the court. But let us not pretend it is that simple, and it is not something a court can fully decide. There are two ladders in that exchange. On where a person was born, the remark could only be aimed one way. On class, schooling and who stands behind each of them, Hanson is the one lower down: she left school early, was thrown out of a party, built her own and went to prison, while the senator she said it to holds a doctorate and was carried by a party\'s ticket. Which ladder a person looks at decides what they see, and in practice the two cannot be cleanly pulled apart: racism and class are complex to separate. So are class and gender, and that is talked about far less. What made this exchange unusual is that both people in it were women. Gender was the same on both sides, so race and class can be seen crossing each other with nothing else in the way. That does not happen often. Some Pakistani Australians would say the remark was fair, and nobody around them would find that strange.',
         'Whether it was racist is one question. How racist is another, and that one has no single answer. Australia is a country where casual racism is also used to show that someone is included. This comment was used to exclude, and it is heard against that background, which takes some of its force away for some listeners and none of it for others. One Pakistani Australian might find it entirely racist. A miner in Ipswich of any background, Pakistani included, might laugh at it. A shift worker in Dubbo might hear a dog whistle. That cannot be put into an easy answer.',
         'She expressed more than racism in that comment. She showed something her voters probably understood and may never have put into words: power is complex, and in frustration it can come out in ways that are hard to understand.',
         'The one thing everyone agrees on is that the two of them are not in the same class and never could be. And one of them was born here. That is a strong thing to put in front of people, and it says a lot more than most are willing to examine. It is uncomfortable. It carries an anger Australians have about the promises of the great Australian dream that never arrived, and that anger was what was on show in that exchange.',
         'You do not get to just say "they are racist". If that is all you say, they will end up in charge of the country, and at some point you will not even be correct.',
         'The finding must not become permission to stop listening to her or to the people who vote for her. A court ruling on one post is not a ruling on them.'],
  'position':['One Nation is labelled a racist party. That label is a very easy way to discredit it, and from my understanding it has not been earned as easily as people use it, or with the weight they give it.',
              'They put Australian citizens first, and they represent a growing part of the population that is otherwise unrepresented, on issues that may be the same as the one I have chosen or different.',
              'I am not saying they are not racist. I am saying the claim seems thinly supported to me, and may be unjustified even where it is made. If people want to challenge that, I welcome it.'],
  'reasoning':['A label does the work of an argument without being one. Once a party is "the racist party", nothing it says has to be answered, and neither does anyone who votes for it.',
               'Judge by actions, not by the label. The test is what the party and its people have actually done, held to the same standard as anyone else.',
               'Racist policies harm people, and men are among them. I recognise that. My vote is rooted in helping myself first: put on your own oxygen mask before attending to others. I see the cost of that and stand by it.',
               'Being wrong about this is possible, which is why it is posted here to be challenged.'],
  'challenges':[('The AI that helps maintain this page, asked by the author to correct him', '29 November 2026',
     ['<b>On the leader, the claim is better supported than the position allows.</b> In November 2024 the Federal Court found that Pauline Hanson\'s 2022 post telling Senator Mehreen Faruqi to "piss off back to Pakistan" was unlawful under section 18C of the Racial Discrimination Act, the law against racial vilification. On 27 July 2026 the Full Federal Court dismissed her appeal on every ground. That is a finding by two courts about what the party\'s leader did, reached on evidence. It is not a label. (<a href="https://www.judgments.fedcourt.gov.au/judgments/Judgments/fca/full/2026/2026fcafc0096">Hanson v Faruqi [2026] FCAFC 96</a>; <a href="https://www.hrlc.org.au/case-summaries/2024-11-25-faruqi-v-hanson">summary of the first judgment</a>.)',
      'It is also not a single incident. Her first speech to Parliament in 1996 said Australia was "in danger of being swamped by Asians". That quotation is from the public record and was not re-checked today.',
      '<b>Where the position holds.</b> The court finding is about one person\'s conduct. It is not a finding that the party is racist, or that the people who vote for it are. "Australian citizens first" is not in itself a claim about race. And the label is used to dismiss voters without answering what they are voting for, which leaves them unrepresented.',
      '<b>So the position needs splitting in two.</b> "The label is used too easily to dismiss people" stands. "The claim is thinly supported" does not stand as applied to the leader, by the author\'s own test of judging actions.'], 'Accepted. The author\'s reply: "I agree with your stance on Pauline Hanson\'s actions." The position was changed the same day and now reads as shown above. The original wording is kept below it.')]},
]
POSITIONS.append(
 {'id':'respect-for-hanson', 'q':'How can the author respect Pauline Hanson without supporting her views?', 'status':'Position held; one fact corrected and accepted, 30 November 2026',
  'position':['My stance on her is complicated. I have a lot of respect for Pauline Hanson without directly supporting her views.',
              'Broadly, she represents a section of the population that is under-represented or not represented at all. The people she represents are not going to hold views the majority likes, almost by definition. It is important that they have representation.',
              'She is challenging not only because of how her actions are viewed. The fact that she exists and has power is challenging in almost every way. The people who align with her are real people and real Australians, and that is not going to go away. Quite the opposite, and people need to see that.',
              'Calling her a racist only adds to her support. It marginalises people who are poorer and less represented than the sanctimonious person making the attack, whether the attack is warranted or not.',
              'When I ran for Flux, the party\'s leader, Max Kaye, put it like this, as I remember it: "We don\'t put down other candidates, no matter how different their views are. Running for election is not easy and nobody is required to do it, and it has a lot of personal cost. You only really know this when you have run. We respect other candidates because they represent the best qualities of people in a democracy: people who care enough to stand for something, and who know that doing so will expose them to harm. We might not agree with their message, but we stand with them as people everyone should celebrate for their bravery and their choice to act on it this way. People who do this are required for democracy to work."',
              'She did something that is beyond my ability, and maybe beyond the ability of any other Australian. She began her career after working in and owning a take-away shop. Look at what her party did at the Victorian election on 28 November 2026: it took apart a party that had held the state for twelve years.',
              'She is called stupid. A stupid person cannot do that. Smart people cannot do that. She needs to be respected for it.',
              'The Aussie battler is Pauline Hanson. Forget her party and look at what she has done. How many people hold her up as a woman to respect? How many times has any other party honestly measured her by that? I do not agree with her. But people need to see it, because it is an achievement that cannot be ignored.'],
  'reasoning':['Standing for election costs the person who does it, and a democracy cannot run without people willing to pay that cost. That earns respect whatever the candidate believes. People who have never run usually cannot see the scale of it.',
               'The record, set down plainly. She left school at 15 and ran a fish and chip shop. In 1996 the Liberal Party dropped her in the middle of a campaign and she won the Labor seat of Oxley anyway, as an independent. She founded a party the next year and it won 11 seats in Queensland the year after. She lost her own seat, was convicted of electoral fraud in 2003 and sentenced to three years, and was released when the conviction was overturned about eleven weeks later. She spent eighteen years out of Parliament. In 2016 she returned to the Senate at the head of her own party with three other senators. In 2026 that party took about a fifth of the vote in Victoria. The author\'s view is that nobody in Australian politics, man or woman, has done this in a comparable way: started outside politics, without wealth or high office behind them, and built a party of their own to a fifth of the vote. The nearest comparisons are Bob Brown and the Greens, and Nick Xenophon in South Australia. Robert Menzies founded a far larger party, but as a former Prime Minister bringing existing organisations together. (The school-leaving age, the length of time in prison and these comparisons are from memory and were not re-checked. Anyone with a better comparison can send it in.)',
               'Skill is a separate question from agreement. What One Nation has done electorally takes political skill of a very high order, and saying so is a statement of fact, not support.',
               'Part of her power comes from people refusing her that respect. It may be that all of it does. Contempt for a politician lands on the people who vote for her, and it gives them a reason to stay.',
               'A democracy has to represent people the majority dislikes, or it is only representing the majority. Unpopular voters who are given no one to vote for do not disappear. They wait for someone who will stand for them.',
               'An accusation can be accurate and still backfire. When it is thrown from above at a politician, the people who voted for her hear it as aimed at them. That is the mechanism by which the label feeds the thing it attacks. It is her whole strategy, whether she knows it or not: every attack from above is turned into proof that the people below are held in contempt.',
               'None of this changes the finding about her own conduct, which the author accepts. See the entry above. Respect for the person who stands and judgment of what she has done are held together.'],
  'challenges':[('The AI that helps maintain this page, checking the facts before publishing', '30 November 2026',
     ['<b>One fact needs adjusting.</b> The author first put it that her party won no seats. Counting was still under way when this was written and nothing had been declared. One Nation took about 20% of first-preference votes statewide. In the lower house it had won no seat, or possibly one. In the upper house it was projected to win at least four. The governing party did lose office, as he says. (<a href="https://www.abc.net.au/news/2026-11-29/vic-election-results-jess-wilson-liberal-victory-one-nation/107438988">ABC, 29 November 2026</a>.)',
      'The wording of the position above has been kept to what the count supports. The point he was making, a fifth of the vote and a twelve-year government gone, does not depend on the seat total.'], 'Accepted. The author\'s reply: the seat figures can be updated as the count comes in, and the point does not need them. Seats are the wrong thing to be watching. His fuller answer is the next entry.')]})

POSITIONS.append(
 {'id':'why-seats-are-the-wrong-measure', 'q':'One Nation won few seats in Victoria. Why does the author say that is the wrong thing to look at?', 'status':'Position held',
  'position':['Zero seats or ten seats is the wrong measure. One Nation did not just change the balance. It turned the party that had governed for twelve years, one that at some stage had the support of more than half the state, into a bystander: present, and no longer deciding anything. And the Greens are the opposition. I am stating that as how it stands now. The count is not finished and it may change, and if it does I will update this. But it is what people can see, and the public has largely accepted it, however uncertain. It matters because it is absurd.',
              'People are celebrating and saying One Nation failed. They are not seeing the size of what happened. I need the people who oppose One Nation to take this seriously, and at the moment they are fixated on dumb tribal circle jerking instead.',
              'This is politics polarising, and it is a response to the two centre parties failing to stay different enough from each other for a vote between them to mean anything. The Greens and One Nation exist to pull the centre parties away from each other.',
              'Once the two centre parties are indistinguishable, the shift goes in a different direction: toward authority. Their shared position sits so close to the average that they can make decisions with confidence, to the point where they do not need public support for them.',
              'That is bad for anyone who is in a minority, and it badly damages any chance of undoing what they decide.',
              'One Nation is as complex as the Greens, and I do not want either of them ever to hold a majority. Their use is the pull they put on the centre, not government. Neither is one thing: poor Greens voters and rich Greens voters are very different people, and neither group really understands One Nation. It is complex, and most people know that.'],
  'reasoning':['A vote only has force if the choices differ. When the two parties that can form government agree, the voter can change who governs and cannot change what is done.',
               'Parties at the edges are how that pressure gets back in. They take votes from the centre party nearest them, and the centre party has to move to win those votes back. Seen this way a big vote share with few seats has still done its work, because the centre party it drew from has been broken.',
               'This is not a new idea. In 1995 the political scientists Richard Katz and Peter Mair described the "cartel party": established parties that drift together, work as one bloc and use the resources of the state to keep themselves in place. They argued that the challenge to parties from outside is really a challenge to that cartel. Pauline Hanson\'s word for the same thing is the "uniparty": her claim that Labor and the Coalition differ very little. One comes from a journal and the other from a campaign, and they point at the same thing. (<a href="https://www.cambridge.org/core/product/458996C30EF168AF3A13A3134AA1ACCE">Katz and Mair, "Changing Models of Party Organization and Party Democracy", Party Politics, 1995</a>, read here through its abstract and summaries, not the full text.)',
               'When the centre parties agree, a law can pass with a huge majority and almost no debate, and no third party can stop it. The ranking has two recent examples. The defence bill passed with Labor and the Coalition voting together, after an inquiry of three hours and debate cut to thirty minutes. The hate speech laws passed the same way, and an amendment to protect political speech was voted down 43 to 12.',
               'Agreement of that kind looks like consensus and works like the absence of a check. People in a minority, of any kind, are the first to be on the wrong side of a decision nobody was able to contest, and a law passed by both sides has no opposition waiting to repeal it.',
               'What would count against this: the two centre parties moving apart again without pressure from the edges, or laws passed by both of them together being routinely reviewed and wound back.'],
  'challenges':[]})

POSITIONS.append(
 {'id':'calling-out-ford', 'q':'Should Clementine Ford be called out for "kill all men", and how strongly?', 'status':'Position held',
  'position':['Yes. "Kill all men" is indefensible, exactly as "kill all women" would be. A call to kill any group of people is indefensible, whoever makes it and whatever they say they meant.',
              'It is a real, published, repeated statement by a public figure with a large platform.',
              'All I see is a party happy to stand next to one person, and not another.'],
  'reasoning':['<b>What is established, in her own words.</b> In an interview with the ABC on 29 September 2016 she said there were collages online &quot;collating tweets where I say \'kill all men\'&quot;, and spoke of tweeting about sending &quot;all men to the bottom of the sea&quot; and &quot;firing all men into the sun with a cannon&quot;. It was said more than once, publicly, by a writer with a large following. (<a href="https://www.abc.net.au/triplej/programs/hack/clementine-ford-fights-like-a-girl/7890828">ABC triple j Hack</a>.)',
               '<b>What is reported.</b> On 23 May 2020, during a pandemic that was killing more men than women, she tweeted that the coronavirus &quot;isn\'t killing men fast enough&quot;. In 2018 a suicide prevention charity cancelled an event she was to speak at after a petition of about 14,000 signatures. (<a href="https://www.pedestrian.tv/news/clementine-ford-coronavirus-tweet-apology/">Pedestrian</a>; <a href="https://www.3aw.com.au/clementine-ford-cancels-application-for-council-grant-in-wake-of-controversial-tweet/">3AW</a>.)',
               '<b>What is not supported, and is not claimed here.</b> That she used it as a hashtag. That she wrote &quot;all men must die&quot;: this appears in headlines and no original was found. That she wrote a line about killing men inside a book at a signing: one unsourced article. Other conduct the author considers worse was not checked for this page and is left out.',
               '<b>The test.</b> Swap the sexes. A man with a large following who tweeted &quot;kill all women&quot;, repeatedly, would not be asked what he really meant. He would be finished. Men die: about 45 a week by suicide in Australia. One standard means the same verdict for both.',
               '<b>The people who chose her company.</b> On 8 April 2026 she stood at a media conference with David Shoebridge and another Greens parliamentarian. Six months later the same man, as leader, stood his own senator down within two days on a letter from people with no direct knowledge. Years of one thing cost nothing. Two weeks of the other cost a man his place.',
               'What would change this: a party or public figure declining to share a platform with her over it, or sharing one with a man known for the reverse.'],
  'challenges':[]})


pb=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · other questions</div><h1>How the author reasons about other things</h1>',
 '<p class="lede">The ranking is about one issue. People ask about others, and criticise the answers. Each one is listed here with the position, the reasoning behind it, and every challenge to it, including the ones that land.</p>',
 f'<p class="note"><a href="{BASE}">Back to the ranking</a> · <a href="{BASE}exchange/">One exchange, read in layers</a> · <a href="{BASE}faq/">Questions people ask</a> · <a href="{BASE}submit/">Challenge a position</a></p>',
 '<p class="how"><b>How to read this:</b> "Position" is the author\'s view, kept close to his own words. "Reasoning" opens when you click it. "Challenges" are listed in order with who made them. A position stays up while it is being challenged, and the outcome is recorded when the author replies: kept, changed, or withdrawn.</p></section>']
for it in POSITIONS:
    pb.append(f'<section id="{it["id"]}"><h2>{E(it["q"])}</h2><p><span class="pill">{E(it["status"])}</span></p>'+(('<h3>Position now</h3>'+''.join(f'<p>{E(x)}</p>' for x in it['now'])+'<h3>Position as first stated</h3>') if it.get('now') else '<h3>Position</h3>')+''.join(f'<p>{E(x)}</p>' for x in it['position'])
      +'<details><summary>See the reasoning</summary><ol>'+''.join(f'<li>{x if x.count("<a href") else E(x)}</li>' for x in it['reasoning'])+'</ol></details>'
      +'<h3>Challenges</h3>'+('' if it['challenges'] else '<p class="note">None yet.</p>')+''.join(f'<div class="party ind"><p class="note">From: {E(w)} · {E(dt)}</p>'+''.join(f'<p>{x}</p>' for x in ps_)+(f'<p><b>Outcome.</b> {E(o)}</p>' if o else '<p class="note">The author has not yet replied.</p>')+'</div>' for w,dt,ps_,o in it['challenges'])
      +f'<p class="note"><a href="{BASE}submit/">Challenge this position</a></p></section>')
COMING = ['Nuclear power and renewables', 'The housing crisis', 'The Reserve Bank raising interest rates', 'Immigration', 'Multiculturalism', 'Innovation']
pb.append('<section id="coming"><h2>Still to be written up</h2><p>The author has named these as questions where his answer is long and took work to reach. Each will be added here with its reasoning as it is written, and each will be open to challenge like the one above.</p><ul>'+''.join(f'<li>{E(x)}</li>' for x in COMING)+'</ul><p>On nuclear power and renewables, the author\'s position today is the opposite of the one he started with. It changed as he understood more and was shown evidence. That entry will say what he used to think and what changed it.</p></section>')
pb.append(f'<footer>Want the author\'s reasoning on something else? <a href="{BASE}submit/">Ask through the form</a>. If it is answered, it is added here.</footer></div>')
pp=page('Fairness Ticket: other questions','How the author of the Fairness Ticket reasons about other issues, with each position open to challenge.',BASE+'positions/','\n'.join(pb))
pp=pp.replace('</head>','<style>details{border:1px solid var(--line);background:var(--surface);padding:.6rem .9rem;max-width:68ch}summary{cursor:pointer;font-weight:600}details ol{margin:.7rem 0 .2rem;padding-left:1.3rem;display:flex;flex-direction:column;gap:.5rem}.pill{font-family:var(--mono);font-size:.78rem;padding:.1rem .5rem;border:1px solid var(--line)}summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}</style></head>',1)
pp=pp.replace(f'<p class="note"><a href="{BASE}submit/">Challenge this position</a></p>','')
pp=re.sub(r'<p class="note"><a href="[^"]*">Back to the ranking</a> · <a href="[^"]*exchange/">One exchange, read in layers</a> · <a href="[^"]*faq/">Questions people ask</a> · <a href="[^"]*submit/">Challenge a position</a></p>','',pp)
pp=re.sub(r'<footer>Want the author\'s reasoning on something else\?.*?</footer>','<footer>This page is archived and is no longer being added to.</footer>',pp,flags=re.S)
(HERE/'positions'/'index.html').write_text(archived(pp,'These are the author\'s positions on questions other than the ranking, as they stood on 30 November 2026.'))
print('built positions/ (archived) with', len(POSITIONS), 'position(s)')


# ---------------------------------------------------------------- the bias, and the job
SRC=BASE+'#sources'
gb=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · the ask</div><h1>The bias, and the job</h1>',
 '<p class="lede">A theory called gamma bias makes a prediction about how men and women are described. This page runs it against two national documents and shows what came out.</p>',
 f'<p class="note"><a href="{BASE}">Back to the ranking</a> · <a href="{BASE}submit/">Submit evidence or a correction</a></p></section>',
 '<section id="what"><h2>What gamma bias is</h2><p>Two psychologists, Martin Seager and John Barry, proposed the term in 2019. Psychology already had names for two errors: exaggerating a difference between the sexes, and playing one down. <a href="#g-gamma">Gamma bias</a> is both happening at once, in a set direction, across four kinds of judgment.</p>'
 '<p class="how"><b>How to read this:</b> each row is a situation a person can be in. Each cell is what the theory predicts happens to public attention when the person is a man or a woman.</p>'
 '<table><tr><th>Situation</th><th>A man</th><th>A woman</th></tr>'
 '<tr><td>Doing good</td><td>played down</td><td>highlighted</td></tr>'
 '<tr><td>Doing harm</td><td>highlighted</td><td>played down</td></tr>'
 '<tr><td>Receiving good</td><td>highlighted</td><td>played down</td></tr>'
 '<tr><td>Receiving harm</td><td>played down</td><td>highlighted</td></tr></table>'
 '<p>Source: Seager and Barry, "Cognitive distortion in thinking about gender issues: gamma bias and the gender distortion matrix", in <i>The Palgrave Handbook of Male Psychology and Mental Health</i>, 2019, pages 87 to 104. <a href="https://doi.org/10.1007/978-3-030-04384-1_5">Link to the chapter</a>.</p></section>',
 '<section id="standing"><h2>How far the theory can be leaned on</h2><p>It is a proposed framework. No independent test of it was found, and it has been <a href="https://www.bps.org.uk/psychologist/examining-gamma-bias">criticised in print</a>. So this page does not use the theory as evidence. It uses it as a name, and measures the pattern directly from official sources. If the theory were withdrawn tomorrow, every figure below would still stand.</p></section>',
 '<section id="run"><h2>The run</h2><p>The matrix above was run against two documents. One is the <a href="https://www.dss.gov.au/national-plan-end-gender-based-violence">National Plan to End Violence against Women and Children 2022 to 2032</a>, the framework all Australian governments work under: 144 pages, about 46,800 words. The other is <a href="https://assets.ourwatch.org.au/assets/Key-frameworks/Change-the-story-Our-Watch-AA.pdf">Change the story, second edition</a>, by Our Watch, the prevention framework the plan draws on: about 66,600 words.</p><p><b>The method.</b> For each situation in the matrix, a phrase about women and the matching phrase about men were chosen, and every occurrence in each document was counted by computer. Whole words only, upper and lower case treated alike. Nothing was left out after counting.</p>'
 '<p class="how"><b>How to read this:</b> each row is a pair of matching phrases. The numbers are how many times the phrase appears in the National Plan and in Change the story. No row is scored. Doing good was not run, because no pair of phrases was found that tests it fairly.</p>'
 '<table><tr><th>Situation</th><th>Phrase about women</th><th>Plan</th><th>Change the story</th><th>Phrase about men</th><th>Plan</th><th>Change the story</th></tr><tr><td>Receiving harm</td><td>violence against women</td><td>193</td><td>725</td><td>violence against men</td><td>0</td><td>0</td></tr><tr><td>Receiving harm</td><td>female victim(s)</td><td>1</td><td>2</td><td>male victim(s)</td><td>0</td><td>0</td></tr><tr><td>Doing harm</td><td>women\'s violence</td><td>0</td><td>1</td><td>men\'s violence</td><td>10</td><td>38</td></tr><tr><td>Doing harm</td><td>perpetrated by women</td><td>0</td><td>0</td><td>perpetrated by men</td><td>3</td><td>11</td></tr><tr><td>Doing harm</td><td>female perpetrator or perpetration</td><td>0</td><td>0</td><td>male perpetrator or perpetration</td><td>5</td><td>6</td></tr><tr><td>Doing harm</td><td>women who use violence</td><td>0</td><td>1</td><td>men who use violence</td><td>0</td><td>5</td></tr><tr><td>Receiving good</td><td>female privilege</td><td>0</td><td>0</td><td>male privilege</td><td>0</td><td>5</td></tr><tr><td>General</td><td>women</td><td>678</td><td>1419</td><td>men</td><td>110</td><td>477</td></tr><tr><td>General</td><td>girls</td><td>42</td><td>106</td><td>boys</td><td>24</td><td>50</td></tr><tr><td>General</td><td>femininity, femininities</td><td>0</td><td>11</td><td>masculinity, masculinities</td><td>21</td><td>176</td></tr></table></section>',
 '<section id="passages"><h2>What each document says about men who are harmed, and women who use violence</h2><p>These are the sentences found by searching each document for men experiencing violence and for women using it. They are quoted whole.</p><h3>National Plan</h3><blockquote>While men can also be victim-survivors of family, sexual and domestic violence, they are more likely to experience violence perpetrated by a male stranger.</blockquote><blockquote>While men can also be victim-survivors of family, domestic and sexual violence, men\'s violence against women, including intimate partner violence, is more prevalent, more often used repeatedly and more likely to lead to serious injury, disability or death.</blockquote><blockquote>In instances where women do use violent behaviours, research shows that it is usually motivated by fear, and is used in self-defence to protect them against violence that their male partners are already perpetrating.</blockquote><blockquote>Aboriginal and Torres Strait Islander men also experience extremely high rates of violence, as both children and adults.</blockquote><blockquote>Although boys and men, as a group, tend to hold privilege and power based on their gender, they can also experience discrimination and violence, including sexual violence and disproportionately harsh discipline as children.</blockquote><h3>Change the story</h3><blockquote>The great majority of both male and female victims experience violence at the hands of a male perpetrator.</blockquote><blockquote>Men\'s experience of violence is more likely to be at the hands of other men.</blockquote><blockquote>While there are women who use violence in their relationships with men, the dynamics and drivers of this violence are different from the violence that men use in their relationships with women.</blockquote><blockquote>Women who use relationship violence often do so to assert their personal autonomy from a partner, rather than to exercise personal authority or coercive control over a partner, and often use force in self-defence or retaliation.</blockquote><blockquote>Australian and international research shows strong links between dominant forms of masculinity and negative health outcomes for men, including depression, suicidal ideation and experiences of violence from other men.</blockquote></section>',
 '<section id="statements"><h2>Targets and statements</h2><p>From the government\'s own targets and announcements. Sources are in <a href="'+SRC+'">the ranking\'s source list</a>.</p><ul><li>The national homicide target counts female victims.</li><li>Ministers cite a woman killed by a partner about every ten days. The same official source records a man killed by a partner every 26 days.</li><li>The Bureau of Statistics found 27% of women and 15% of men have experienced violence or abuse by a partner. That 15% is about 1.5 million men.</li><li>In the $217.6 million package of 25 November 2026, men are named as the source of violence. Male victims are not named.</li></ul></section>',
 '<section id="limits"><h2>Limits of the run</h2><ul><li>Both documents are, by their titles, about violence against women. The counts show what is inside that scope.</li><li>Counting phrases misses other wordings. "Both male and female victims" contains no count for "male victim", and the one count for "female victim" in the National Plan is the title of a cited paper.</li><li>A count says how often something is said. It does not say whether it is true.</li><li>The documents were read by computer from their published files. The text of the National Plan came from an archived copy of the government\'s file.</li><li>Anyone can repeat this. The method is three lines above, and both documents are public.</li></ul></section>',
 '<section id="job"><h2>The job</h2><p>The <a href="'+BASE+'#point">one ask</a> on this site is an office for men, standing next to the Office for Women. Its job is narrow: measure this bias, publish the measurements, and remove it. Until it is gone, that is the sole job.</p><p>It is done when these are true:</p><ul>'
 '<li>National targets count victims of both sexes.</li>'
 '<li>When a figure for one sex is cited from an official source, the figure for the other sex from the same source is cited with it.</li>'
 '<li>Funding follows the measured harm, with a floor for every group. Women are harmed more often and should receive more. Proportion does not mean equal, and it does not mean nothing.</li>'
 '<li>The two situations not measured today, doing good and receiving good, have been measured.</li></ul>'
 '<p>Any department could start counting tomorrow, with or without an office. The risk of leaving it to nobody is that there is then no data to show whether the system has drifted into inequality, in either direction.</p></section>',
 '<section id="not"><h2>What this does not ask for</h2><ul><li>It does not ask for anything women have won to be reduced or removed.</li><li>It does not say the government\'s work for women is wrong.</li><li>It does not say men are harmed more than women.</li></ul></section>',
 '<section id="glossary"><h2>Glossary</h2><dl><dt id="g-gamma">Gamma bias</dt><dd>A term proposed by Seager and Barry in 2019 for exaggerating some differences between the sexes while playing others down, in a consistent direction. A proposed framework that has not been independently tested. On this page it is a name for a pattern; the pattern is measured from official sources.</dd><dt>Office for Women</dt><dd>The office inside the Department of the Prime Minister and Cabinet that looks at government policy for its effect on women.</dd></dl></section>',
 f'<footer>Think a row in the table is wrong, or have a measurement to add? <a href="{BASE}submit/">Send it in</a>.</footer></div>']
(HERE/'bias').mkdir(exist_ok=True)
(HERE/'bias'/'index.html').write_text(page('Fairness Ticket: the bias, and the job','Gamma bias: the pattern the Fairness Ticket documents, what the public record shows, and the narrow job of an office for men.',BASE+'bias/','\n'.join(gb)).replace('</head>','<style>blockquote{margin:.5rem 0;padding:.6rem 1rem;border-left:4px solid var(--muted);background:var(--surface);max-width:68ch}</style></head>',1))
print('built bias/')

# ---------------------------------------------------------------- being tracked
_wj=json.loads((HERE/'watch.json').read_text())
wb=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · open questions</div><h1>Being tracked</h1>',
 '<p class="lede">The count records what people said and did. It cannot record whether what they said is true. Questions like that are tracked here until they are settled.</p>',
 f'<p class="note"><a href="{BASE}">Back to the count</a> · <a href="{BASE}submit/">Send evidence on any of these</a></p></section>']
for w in _wj:
    wb.append(f'<section id="{w["id"]}"><h2>{E(w["title"])}</h2><p><b>Status:</b> {E(w["status"])} Opened {E(w["opened"])}.</p>'
     '<h3>What has been said</h3><p class="how"><b>How to read this:</b> each row is one statement, oldest first, with who made it and where it can be checked.</p><div class="tw"><table><tr><th>When</th><th>Who</th><th>What</th><th>Source</th></tr>'+''.join(f'<tr><td>{E(x["date"])}</td><td>{E(x["who"])}</td><td>{E(x["what"])}</td><td>{x["source"]}</td></tr>' for x in w['statements'])+'</table></div>'
     '<h3>What is known</h3><ul>'+''.join(f'<li>{E(x)}</li>' for x in w['known'])+'</ul>'
     '<h3>What would confirm it</h3><ul>'+''.join(f'<li>{E(x)}</li>' for x in w['confirm'])+'</ul>'
     '<h3>What would contradict it</h3><ul>'+''.join(f'<li>{E(x)}</li>' for x in w['contradict'])+'</ul>'
     '<h3>Log</h3><ul>'+''.join(f'<li><b>{E(x["date"])}.</b> {E(x["note"])}</li>' for x in w['log'])+'</ul></section>')
wb.append(f'<footer>Know something that settles one of these? <a href="{BASE}submit/">Send it in</a> with a source.</footer></div>')
(HERE/'watch').mkdir(exist_ok=True)
(HERE/'watch'/'index.html').write_text(page('Fairness Ticket: being tracked','Open questions the Fairness Ticket is tracking, starting with whether the government is working on an office for men.',BASE+'watch/','\n'.join(wb)))
print('built watch/ with', len(_wj), 'open question(s)')

# ---------------------------------------------------------------- what they said in Parliament
_HL=lambda i,t: f'<a href="https://parlinfo.aph.gov.au/parlInfo/search/display/display.w3p;query=Id%3A%22{i.replace("/","%2F")}%22">{E(t)}</a>'
_sn=sorted({x['speaker'] for x in SJ['speeches']}, key=lambda n:(n.split()[-1].lower(),n))
_pairs=[]
for c in CELLS:
    w=[x for x in SJ['phrases'] if x['cell'].capitalize()==c and x['sex']=='women']; m=[x for x in SJ['phrases'] if x['cell'].capitalize()==c and x['sex']=='men']
    for a,b in zip(w,m): _pairs.append((c,a,b))
sd=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · the official record</div><h1>What they said in Parliament</h1>',
 f'<p class="lede">Every speech in the House of Representatives and the Senate from {SJ["window"][0]} to {SJ["window"][1]} that used one of 24 phrases, counted by speaker. Nothing here is scored.</p>',
 f'<p class="note"><a href="{BASE}">Back to the count</a> · <a href="{BASE}bias/">The bias, and the job</a> · <a href="{BASE}posts/">What they posted</a> · <a href="{BASE}submit/">Submit a correction</a></p></section>',
 '<section id="rule"><h2>What was picked, and how it was counted</h2><ul>'
 '<li><b>Source:</b> the Parliament of Australia\'s own search of Hansard, the official record of what is said in both houses.</li>'
 f'<li><b>Period:</b> {SJ["window"][0]} to {SJ["window"][1]}. The first date is the start date used across this site.</li>'
 '<li><b>Phrases:</b> 24, in twelve mirrored pairs. Each phrase about women has a matching phrase about men. The pairs are sorted into the four situations of the <a href="'+BASE+'bias/">gamma bias matrix</a>.</li>'
 '<li><b>What is counted:</b> a speech counts once for a phrase if the phrase appears in it anywhere. The search treats upper and lower case alike.</li>'
 f'<li><b>Left out:</b> {SJ["no_speaker"]} matching records with no single speaker, such as debate headings and petitions.</li>'
 '<li>A count says a phrase was used. It does not say how. Each speech is linked so it can be read.</li></ul></section>',
 '<section id="all"><h2>The whole Parliament</h2><p class="how"><b>How to read this:</b> each row is a pair of matching phrases. The numbers are how many records in the period contain each phrase, before records with no single speaker are left out. International Women\'s Day falls in March, outside the period.</p><div class="tw"><table><tr><th>Situation</th><th>Phrase about women</th><th>Speeches</th><th>Phrase about men</th><th>Speeches</th></tr>'+''.join(f'<tr><td>{c}</td><td><a href="{E(a["url"])}">{E(a["phrase"])}</a></td><td>{a["n"]}</td><td><a href="{E(b["url"])}">{E(b["phrase"])}</a></td><td>{b["n"]}</td></tr>' for c,a,b in _pairs)+'</table></div></section>',
 '<section id="people"><h2>By speaker</h2><p class="how"><b>How to read this:</b> each row is one person. Each pair of columns is one situation: the number of that person\'s speeches using a phrase about women (W), then a phrase about men (M). Presiding officers are marked, because much of what they say is procedure.</p><div class="tw"><table><tr><th>Speaker</th>'+''.join(f'<th>{c} W</th><th>{c} M</th>' for c in CELLS)+'</tr>'+''.join(f'<tr><td class="t"><a href="#{re.sub(r"[^a-z]","",n.lower())}">{E(n)}</a>{" (presiding)" if any(x["presiding"] for x in SJ["speeches"] if x["speaker"]==n) else ""}</td>'+''.join(f'<td>{quad(n)[c][0]}</td><td>{quad(n)[c][1]}</td>' for c in CELLS)+'</tr>' for n in _sn)+'</table></div></section>']
for n in _sn:
    sd.append(f'<section id="{re.sub(r"[^a-z]","",n.lower())}"><h3>{E(n)}</h3><ul>'+''.join(f'<li>{x["date"]}: {_HL(x["id"],x["title"])} <span class="src">Phrases: {E(", ".join(x["phrases"]))}</span></li>' for x in sorted([x for x in SJ["speeches"] if x["speaker"]==n], key=lambda x:(x["date"][6:],x["date"][3:5],x["date"][:2])))+'</ul></section>')
sd.append(f'<footer>Think a speech is missing or wrongly attributed? <a href="{BASE}submit/">Send it in</a>.</footer></div>')
(HERE/'said').mkdir(exist_ok=True)
(HERE/'said'/'index.html').write_text(page('Fairness Ticket: what they said in Parliament','Speeches in the Australian Parliament from 15 October to 30 November 2026 using mirrored phrases about women and men, counted by speaker and linked to Hansard.',BASE+'said/','\n'.join(sd)).replace('</head>','<style>.src{color:var(--muted);font-size:.88rem}section ul{max-width:76ch}h3{margin:.2rem 0}</style></head>',1))
print('built said/ with', len(SJ['speeches']), 'speeches by', len(_sn), 'speakers')

# ---------------------------------------------------------------- what they posted
_pj=json.loads((HERE/'posts.json').read_text())
def _pl(x): return f'<a href="{E(x["link"])}">post</a>' if x['link'] else 'no direct link captured'
pg=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · their own words</div><h1>What they posted</h1>',
 f'<p class="lede">A count of recent public Facebook posts by people in the blocks, read on {_pj["read_on"]}. Each post that fits the rule is quoted and linked. Nothing here is scored.</p>',
 f'<p class="note"><a href="{BASE}">Back to the count</a> · <a href="{BASE}bias/">The bias, and the job</a> · <a href="{BASE}submit/">Submit a post we missed</a></p></section>',
 '<section id="rule"><h2>What was picked, and how it was counted</h2><ul>'
 '<li><b>Who:</b> the thirteen people in the blocks. Two pages could not be found: '+' and '.join(_pj['not_found'])+'.</li>'
 '<li><b>What:</b> the posts visible on each person\'s public page after scrolling back thirty screens. That gave between 46 and 58 posts each. The time covered differs from person to person.</li>'
 '<li><b>About men:</b> a post counts if it contains any of: International Men\'s Day, Movember, men\'s health, men\'s mental health, male suicide, suicide, men\'s shed, prostate, "men and boys", or fathers together with mental health or depression.</li>'
 '<li><b>About violence:</b> a post counts if it contains any of: violence against women, 16 Days of Activism, domestic violence, family violence, gender-based violence, sexual violence, elimination of violence, coercive control.</li>'
 '<li><b>A word for men:</b> among the posts about violence, the number that contain the word men, man, male, boy, boys, father or dad. The sentences are quoted so the reader can see how the word is used.</li>'
 '<li>The dates of the posts were not captured. Some may be from before 15 October 2026, the start date used for the count.</li>'
 '<li>The matching was done by computer, the same way for everyone. It is a sample and not a full search. Reactions and comment numbers were not captured.</li></ul></section>',
 '<section id="table"><h2>The count</h2><p class="how"><b>How to read this:</b> each row is one person. "Read" is how many posts were looked at. The other columns are how many of those posts fit each rule above. A zero means none of the posts read fit the rule, not that the person has never posted on it.</p>'
 '<div class="tw"><table><tr><th>Person</th><th>Read</th><th>About men</th><th>About violence</th><th>Of those, with a word for men</th></tr>'+''.join(f'<tr><td class="t"><a href="#q{i}">{E(o["name"])}</a></td><td>{o["read"]}</td><td>{len(o["men"])}</td><td>{len(o["violence"])}</td><td>{sum(1 for x in o["violence"] if x["men"])}</td></tr>' for i,o in enumerate(_pj['people']))+'</table></div></section>']
for i,o in enumerate(_pj['people']):
    b=f'<section id="q{i}"><h2>{E(o["name"])}</h2><p class="note"><a href="{E(o["page"])}">Their page</a> · {o["read"]} posts read</p>'
    if not o['men'] and not o['violence']: b+='<p>None of the posts read fit either rule.</p>'
    if o['men']: b+='<h3>About men</h3><ul>'+''.join(f'<li>"{E(x["quote"])}" ({_pl(x)})</li>' for x in o['men'])+'</ul>'
    if o['violence']: b+='<h3>About violence</h3><ul>'+''.join(f'<li>"{E(x["quote"])}" ({_pl(x)})'+(('<br><span class="src">Sentences with a word for men: '+' '.join('"'+E(m)+'"' for m in x['men'])+'</span>') if x['men'] else '')+((' <br><span class="src">Note: '+E(x['note'])+'</span>') if x.get('note') else '')+'</li>' for x in o['violence'])+'</ul>'
    pg.append(b+'</section>')
pg.append(f'<footer>Missed a post, or think one is sorted wrongly? <a href="{BASE}submit/">Send it in</a>.</footer></div>')
(HERE/'posts').mkdir(exist_ok=True)
(HERE/'posts'/'index.html').write_text(page('Fairness Ticket: what they posted','A count of recent public Facebook posts by members of Parliament about men and about violence, quoted and linked.',BASE+'posts/','\n'.join(pg)).replace('</head>','<style>.src{color:var(--muted);font-size:.88rem}section ul{max-width:72ch}</style></head>',1))
print('built posts/')

# ---------------------------------------------------------------- what was done to be fair
_dec=json.loads((HERE/'decisions-data.json').read_text())
_acts=sum(len(a) for _,_,a in COUNT)
fr=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · record</div><h1>What was done to be fair</h1>',
 f'<p class="lede">One page setting out the steps taken to be fair to the people counted on the Fairness Ticket, and the steps not taken. As at version {VERSIONS[-1][0]}, {VERSIONS[-1][2]}.</p>',
 f'<p class="note"><a href="{BASE}">Back to the count</a> · <a href="{BASE}changes/">The change record</a> · <a href="{BASE}submit/">Submit a correction</a></p></section>',
 '<section><h2>What the page is</h2><p>A count of acts on the public record by '+str(len(COUNT))+' members of the Australian Parliament: '+str(_acts)+' acts in all. Each act is marked as moving toward, or away from, one stated point. The page says of itself that it is not correct, that it takes a biased stance, that it never aimed to be neutral, and that it does not aim to misrepresent anyone.</p></section>',
 '<section><h2>Steps taken</h2><ol>'
 f'<li><b>Every act links to a published source.</b> Since version 13 the page cannot be built if an act has no link. All {_acts} acts carry one.</li>'
 '<li><b>An act the author had witnessed was held off the page until a published source was found.</b> It was restored on his own account for two versions, marked as his, and then replaced with the person\'s own published words.</li>'
 '<li><b>A wrongly attributed statement was removed when it was found</b>, in version 13, and the change record says whose error it was.</li>'
 '<li><b>Wording was changed to match the sources</b> where earlier versions had paraphrased more strongly than the source supports.</li>'
 '<li><b>A claim was withdrawn when its source could not be found</b>, in version 7, and the page says it does not make that claim.</li>'
 '<li><b>Presumptions are stated.</b> Where a person has been charged and not convicted, the page says so and says they are owed the same presumption as anyone else. Where an inquiry has not reported, the page says so.</li>'
 '<li><b>What is not known is listed</b> on the page, under that heading.</li>'
 f'<li><b>Every version is kept public.</b> {len(VERSIONS)} versions, each readable, with a record of every change, the reason for it, and what the author and the AI said at the time, including where they disagreed.</li>'
 f'<li><b>A way to correct the page has been open since 29 November 2026</b> to anyone, including the people counted. Each decision is published, and a decision not to make a change can be challenged. Decisions published so far: {len(_dec)}.</li>'
 '<li><b>The method is stated and unweighted.</b> Every act counts the same, +1 or −1, and the rule for what counts is on the page.</li>'
 '<li><b>The count has a start date</b>, 15 October 2026, applied to every act whichever way it counts. Applying it removed acts the author had asked to be added.</li>'
 '<li><b>No party is named</b> in the count. People are grouped only by their number.</li>'
 f'<li><b>The code and data are public</b>, with a dated history of every change: <a href="{REPO}">{REPO}</a>.</li>'
 '<li><b>The AI that drafted the page published an account of its own bias</b>, and a note that its calibration has not been checked.</li></ol></section>',
 '<section><h2>Steps not taken</h2><ul>'
 '<li>Nobody counted on the page has been contacted directly or asked to respond.</li>'
 '<li>Not every member\'s record was searched. A person may have no act counted because nothing was found.</li>'
 '<li>The list of members came from a public encyclopaedia and was not checked against the Parliament\'s own list.</li>'
 '<li>Some acts rest on a news report or an opinion piece and not on a transcript. Each source is linked so this can be seen.</li>'
 '<li>Whether an act moves toward or away from the point is the author\'s judgment in every case.</li></ul></section>',
 '<section><h2>How a claim is treated</h2><p>A claim that nobody has sent a correction for is not considered challenged. A claim that has been challenged is listed on the <a href="'+BASE+'decisions/">decisions page</a> with the outcome.</p></section>',
 '<footer>This page is generated from the same files as the count, so its numbers change when the count does.</footer></div>']
(HERE/'fair').mkdir(exist_ok=True)
(HERE/'fair'/'index.html').write_text(page('Fairness Ticket: what was done to be fair','A one-page record of the steps taken, and not taken, to be fair to the people counted on the Fairness Ticket.',BASE+'fair/','\n'.join(fr)))
print('built fair/')

# ---------------------------------------------------------------- one exchange, read in layers
xb=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · one exchange</div><h1>Two posts that hold the whole country</h1>',
 '<p class="lede">In September 2022 two Australian senators exchanged a few sentences. Most people saw one thing in it and stopped. The author\'s view is that almost everything about where Australia is now can be read out of that exchange, if it is read in layers.</p>',
 f'<p class="note"><a href="{BASE}">Back to the ranking</a> · <a href="{BASE}faq/">Questions people ask</a> · <a href="{BASE}submit/">Challenge this reading</a></p></section>',

 '<section id="what"><h2>What was said</h2><p>Queen Elizabeth II died on 8 September 2022. The next day Senator Mehreen Faruqi, of the Greens, posted this, and went on to call for a treaty with First Nations, reparations and a republic:</p>'
 '<blockquote>Condolences to those who mourn the Queen. I cannot mourn the leader of a racist empire built on stolen lives, land and wealth of colonized people.</blockquote>'
 '<p>Senator Pauline Hanson, of One Nation, replied:</p>'
 '<blockquote>Your attitude appals and disgusts me. When you immigrated to Australia you took every advantage of this country. You took citizenship, bought multiple homes, and a job in a parliament. It\'s clear you\'re not happy, so pack your bags and piss off back to Pakistan.</blockquote>'
 '<p>Faruqi took it to court. In November 2024 the Federal Court found the reply unlawful under section 18C of the Racial Discrimination Act, called it a racist attack, and ordered Hanson to delete it and pay costs. In July 2026 the Full Federal Court dismissed her appeal.</p>'
 '<p class="note">Optional, before reading on: what did you see in it first? Race, class, power, a promise, or grief for a queen? The rest of this page goes through them one at a time.</p></section>',

 '<section id="first"><h2>Two things first</h2><p>Racism is not acceptable. What Hanson said was wrong, and the author accepts the finding of the courts. Nothing below is offered to justify it.</p><p>It is also not that simple, and a ruling on one post must not become permission to stop listening to her or to the people who vote for her. A court can decide whether a line was crossed. It cannot decide what the exchange meant.</p></section>',

 '<section id="layer1"><h2>Layer one: what the words did</h2><p>They excluded. "Go back where you came from" says that a person is not one of us and so has no say. The judge called it a racist trope and found it tells migrants they are second-class citizens.</p><p>It also cannot be returned. There is nowhere Faruqi could tell Hanson to go. Rough words between equals work because either one can throw them back. This one runs in a single direction, which is exactly why it showed power.</p></section>',

 '<section id="layer2"><h2>Layer two: the two women</h2><p class="how"><b>How to read this:</b> each row is one fact about each senator. Rows marked "from memory" were not re-checked for this page.</p><div class="tw"><table>'
 '<tr><th></th><th>Mehreen Faruqi</th><th>Pauline Hanson</th></tr>'
 '<tr><td class="t">Born</td><td>1963, Lahore, Pakistan</td><td>1954, Brisbane</td></tr>'
 '<tr><td class="t">Schooling</td><td>Engineering degree, then a master\'s and a doctorate in Sydney</td><td>Left school at 15 (from memory)</td></tr>'
 '<tr><td class="t">Work before politics</td><td>Engineer, university academic, consultant</td><td>Ran a fish and chip shop in Ipswich</td></tr>'
 '<tr><td class="t">First seat</td><td>Chosen by the Greens to fill a vacancy in the New South Wales upper house, 2013</td><td>Dropped by the Liberals mid-campaign in 1996; won the Labor seat of Oxley anyway, as an independent</td></tr>'
 '<tr><td class="t">Into the Senate</td><td>Won her party\'s preselection, appointed to a vacancy in 2018, elected on its ticket since (from memory)</td><td>Elected in 2016 at the head of a party she founded, bringing three senators with her</td></tr>'
 '<tr><td class="t">Setbacks</td><td>Lost her party\'s leadership ballot in 2026</td><td>Lost her seat; convicted in 2003, sentenced to three years, freed on appeal; eighteen years out of Parliament</td></tr>'
 '<tr><td class="t">Who is behind her</td><td>Greens voters: inner-city, younger, with degrees</td><td>A party on about a fifth of the vote: outer-suburban and regional, lower-income, without degrees</td></tr>'
 '</table></div><p>The one thing everyone agrees on is that these two are not in the same class and never could be. And one of them was born here.</p></section>',

 '<section id="layer3"><h2>Layer three: two ladders, and one thing held still</h2><p>On where a person was born, the remark could only be aimed one way. On class, schooling and who stands behind each of them, Hanson is the one lower down. Which ladder a person looks at decides whether they see a punch down or a punch up, and in practice the two cannot be cleanly pulled apart. Racism and class are complex to separate. So are class and gender, and that is talked about far less.</p><p>What makes this exchange unusual is that both people in it were women. Gender was the same on both sides, so race and class can be seen crossing each other with nothing else in the way. That does not happen often. And the public argument flattened it to one ladder anyway.</p></section>',

 '<section id="layer4"><h2>Layer four: read her reply again</h2><p>Before the last sentence, Hanson lists three things: citizenship, multiple homes, and a job in a parliament. That is a list of what the country gave. It is the content of the Australian dream, and she is saying it to someone who arrived as an adult and got all of it.</p><p>For the people Hanson speaks for, that is the broken promise in a single picture. The dream was supposed to be theirs by being here. It went to someone who came with the credentials they never had a way to get, and who then, as they heard it, said the country was built on theft. The last sentence is the ugly form that took. The anger underneath it is about class, and about who the country kept its word to.</p><p>That is what the author means when he says she expressed more than racism: power is complex, and in frustration it comes out in ways that are hard to understand. Her voters understood it perfectly.</p></section>',

 '<section id="layer5"><h2>Layer five: how racist, and to whom</h2><p>Whether it was racist is one question. How racist is another, and it has no single answer. Australia is a country where rough talk about where someone is from is also used to show they belong. This comment was used to exclude, and it is heard against that background.</p><ul><li>One Pakistani Australian finds it entirely racist.</li><li>A miner in Ipswich of any background, Pakistani included, laughs at it.</li><li>A shift worker in Dubbo hears a dog whistle.</li></ul><p>All three are hearing the same sentence correctly from where they stand. A court picks one listener and returns yes or no. That is a fair test for a court, and it is not the whole of what happened.</p></section>',

 '<section id="layer6"><h2>Layer six: the machine</h2><p>What happened next is a loop, and it is the reason this matters beyond two people.</p><ol><li>There is a real grievance that nobody with power is answering.</li><li>Someone voices it, roughly, in the language of the people who hold it.</li><li>The response goes to the roughness and to the person: stupid, racist, low intelligence.</li><li>Her voters hear that as aimed at them, because it is. It confirms what they already believed, that they are held in contempt.</li><li>Loyalty hardens. The attack has made her stronger, and the next one does it again.</li></ol><p>Commentators can see this. One called it "grievance as a political resource". What they do not see is that they are the ones supplying it. The same loop elected Donald Trump, and that is not a coincidence.</p><p>It has an off switch, and it is not hard to find: answer the grievance. No one has tried it.</p></section>',

 '<section id="layer7"><h2>Layer seven: the numbers</h2><p class="how"><b>How to read this:</b> these come from different surveys taken at different times, so they are indications, not one measurement.</p><ul><li>In mid-2026, 47% of Australians were satisfied with Hanson\'s performance and 47% were not. Almost nobody was undecided. In one poll her net rating was the best of any leader.</li><li>Published commentary about her is close to uniformly hostile. So it is written almost entirely by one of two camps of equal size.</li><li>84% of Australians say multiculturalism has been good for the country. Add that to her 47% and the total passes 100, which means at least 31% of Australians are in both groups. At least two in three of the people satisfied with her also think multiculturalism has been good.</li><li>At the Victorian election on 28 November 2026 her party took about a fifth of the vote, and a government of twelve years was reduced to a bystander. The Greens won the inner city, including Footscray, Labor\'s working-class heartland for a century. One Nation\'s strongest results were on the city\'s outer edge.</li></ul><p>"Her supporters are racists" cannot describe most of them, on those numbers. Whatever they are responding to, for most it is not opposition to a multicultural Australia.</p></section>',

 '<section id="whole"><h2>What it adds up to</h2><p>The author\'s words:</p><blockquote>Pauline Hanson is Australia. You cannot deny that any more than you can fight a storm. She is a phenomenon that is powered by the opposition.</blockquote><p>She left school at 15, was thrown out of a party, built her own, went to prison, lost for eighteen years and came back with a fifth of a state. The author does not agree with her. He holds that the achievement cannot be ignored, that she is the Aussie battler, and that no other party has ever honestly measured her by what she has done.</p><p>The warning follows from the machine. You do not get to just say "they are racist". If that is all you say, they will end up in charge of the country, and at some point you will not even be correct.</p></section>',

 '<section id="limits"><h2>What this reading rests on</h2><ul><li>The two posts are quoted from a published summary of the first judgment. The court\'s own pages could not be opened; the appeal outcome is from news reports of it.</li><li>The reading of Hanson\'s list as the Australian dream is the author\'s interpretation. The court made no finding about that part of her reply.</li><li>School-leaving age and parts of both careers are from memory.</li><li>The poll and survey figures are from different sources and dates. The 31% is a floor from arithmetic, not a measured overlap.</li><li>No analysis of One Nation\'s Victorian vote by income or education had been published when this was written. "Outer edge" rests on two seats.</li><li>Everything here can be challenged, and the people best placed to do it are other Australians who read that exchange differently.</li></ul></section>',

 f'<footer>Sources: <a href="https://www.hrlc.org.au/case-summaries/2024-11-25-faruqi-v-hanson">summary of Faruqi v Hanson [2024] FCA 1264</a>; <a href="https://www.judgments.fedcourt.gov.au/judgments/Judgments/fca/full/2026/2026fcafc0096">Hanson v Faruqi [2026] FCAFC 96</a>; <a href="https://scanloninstitute.org.au/mapping-social-cohesion-2025/">Mapping Social Cohesion 2025</a>; <a href="https://www.abc.net.au/news/2026-11-29/greens-celebrate-historic-victorian-success/107438624">ABC on the Victorian result</a>.</footer></div>']
xp=page('Fairness Ticket: one exchange','The 2022 exchange between Pauline Hanson and Mehreen Faruqi, read in layers: race, class, power, the Australian dream and what came after.',BASE+'exchange/','\n'.join(xb))
xp=xp.replace('</head>','<style>blockquote{margin:0;padding:.7rem 1rem;border-left:4px solid var(--muted);background:var(--surface);max-width:68ch;font-style:italic}ol{margin:0;padding-left:1.3rem;max-width:68ch;display:flex;flex-direction:column;gap:.45rem}</style></head>',1)
(HERE/'exchange'/'index.html').write_text(archived(xp,'This page reads one 2022 exchange between two senators. It was archived on 30 November 2026.'))
print('built exchange/')


# ---------------------------------------------------------------- the Steele-John affair
SJ_TIME = [
 ('2016', 'The Western Australian Greens respond to allegations about Steele-John. Their co-convenors later say the allegations "were not substantiated and the named persons have never lodged a formal complaint". The branch keeps a 47-page document on how to answer the rumours.', 'Established'),
 ('2025', 'He has a brief relationship. He later says the woman was abusive toward him, that she made a complaint of sexual assault, and that police closed it with no charges.', 'His account'),
 ('30 September 2026', 'The Greens elect a new leader, David Shoebridge. Steele-John stands for deputy and receives two of eleven votes.', 'Established'),
 ('13 October 2026', 'Seven current and former party staff and officials send the leader a letter of allegations about his conduct around women, covering 2017 to 2025. None of the seven is a direct complainant.', 'Reported'),
 ('15 October 2026', 'The matter becomes public. The leader says Steele-John has taken leave and that the Western Australian branch will commission an independent inquiry.', 'Established'),
 ('16 October 2026', 'A newspaper reports the 47-page document.', 'Reported'),
 ('18 October 2026', 'Steele-John publishes a six-page statement. He denies wrongdoing, says he is not on leave, says the leader pressured him to take leave and told the media without his agreement, and blames a faction in his state branch.', 'Established that he said it'),
 ('23 October 2026', 'After trying to attend Senate estimates remotely, he says he will stay away from Parliament until the investigation is complete.', 'Reported'),
 ('4 November 2026', 'Detectives from the Western Australian police family violence investigation squad charge a 40-year-old Perth woman, whom police allege is his former partner, with aggravated stalking with intent to intimidate and with demanding property by written threats. She is due in Perth Magistrates Court the next day. She is charged, not convicted. No outcome of that hearing was found.', 'Reported by several outlets'),
 ('30 November 2026', 'No outcome of the inquiry has been reported.', 'As far as could be found'),
]
SJ_CLAIMS = [
 ('The letter came from inside the Greens.', 'Seven current and former staff and party officials signed it.', 'Established'),
 ('None of the seven was a direct complainant.', 'Two outlets.', 'Reported'),
 ('The party had already examined earlier allegations and found them not substantiated.', 'The branch\'s own statement.', 'Established'),
 ('He was put on leave before any specific allegation was put to him.', 'He says so. The leader\'s office says it understood he had agreed.', 'Disputed'),
 ('The complaint of sexual assault was investigated by police and closed.', 'He says so. Not independently confirmed.', 'His account'),
 ('His former partner has been charged with stalking and attempted extortion.', 'Several outlets, citing the police. The charges were laid by family violence detectives.', 'Reported'),
 ('The charged woman is connected to the allegations in the letter.', 'He says the allegations trace in part to that relationship. No news report makes the connection; they set the two matters side by side.', 'His account'),
 ('The motive for the letter was factional.', 'He says so, pointing to a contest in the Western Australian branch over a Senate preselection.', 'His claim'),
 ('Who was behind the letter, and why.', 'Nothing.', 'Not known'),
 ('Whether the allegations in the letter are true.', 'An inquiry was commissioned. It has not reported.', 'Not known'),
]
sb=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · one case</div><h1>The Steele-John affair, claim by claim</h1>',
 '<p class="lede">Senator Jordon Steele-John is first in the ranking, and his place is provisional. This page sets out what happened, and gives every claim exactly the support it has and no more.</p>',
 f'<p class="note"><a href="{BASE}">Back to the ranking</a> · <a href="{BASE}submit/">Send evidence or a correction</a></p></section>',
 '<section><h2>What happened, in order</h2><p class="how"><b>How to read this:</b> the last column says how well each line is supported. "Established" means on the public record and not disputed. "Reported" means published by a news outlet. "His account" means he says it and nobody has confirmed it.</p><div class="tw"><table><tr><th>When</th><th>What</th><th>Support</th></tr>'
 +''.join(f'<tr><td class="t">{E(a)}</td><td>{E(b)}</td><td>{E(c_)}</td></tr>' for a,b,c_ in SJ_TIME)+'</table></div></section>',
 '<section><h2>Each claim, and how far it is supported</h2><div class="tw"><table><tr><th>Claim</th><th>What supports it</th><th>Level</th></tr>'
 +''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td><td class="t">{E(c_)}</td></tr>' for a,b,c_ in SJ_CLAIMS)+'</table></div>'
 '<p>So this much can be said: the letter came from inside the party, from people without direct knowledge, about matters the party had looked at before. Everything about who and why is unknown.</p></section>',
 '<section><h2>Looked for and not found</h2><p>The author had read a suggestion that the letter was connected to the party\'s leadership ballot two weeks earlier. An earlier version of the ranking listed that as circumstantial. It was then checked properly:</p><ul><li>Five published accounts of the affair were read. None makes the connection.</li><li>The commentary the author remembered was looked for. What was found does not mention the ballot.</li><li>The only person with a stated view of the motive, Steele-John, points to his own state branch.</li></ul><p>The claim has been withdrawn. This page does not say, and does not suggest, that any candidate in that ballot or anyone acting for one had anything to do with the letter. To name anyone as responsible without direct knowledge would be the same act the letter is criticised for.</p></section>',
 '<section><h2>What he said</h2><ul><li>"It took people close to me to make me realise that I was experiencing domestic violence."</li><li>"When processes meant to protect victims are turned into weapons in preselection contests, everyone loses. Survivors become less likely to be believed. Real complaints are treated with suspicion."</li><li>"People accused of unacceptable behaviour often proclaim themselves to be the victim."</li><li>He asked for the allegations to be investigated "fairly and thoroughly" and said he would take part.</li></ul></section>',
 '<section><h2>An argument made by women who want him heard</h2><p>Some of the strongest objections to how this was handled have come from women, including disabled women and women who have themselves survived violence. They are not named or quoted here. The argument, in this page\'s words, runs like this:</p><ul><li>The allegations must be investigated and complainants protected. Nobody is above scrutiny.</li><li>Being accountable does not automatically mean being removed from the job voters gave him. If his presence in Parliament puts anyone at risk, name the risk and guard against it.</li><li>Women\'s vulnerability is being used as the reason for a political consequence, without anyone showing the consequence protects a single woman. Being championed without being asked is its own kind of condescension.</li><li>The letter came from people whose own interests have not been tested. The useful question is who gains if he is absent, and who loses.</li><li>Those who lose include disabled women who depend on the scrutiny of disability funding he was carrying out in Parliament.</li></ul><p>None of this says he is innocent. It says that protection which leaves more women worse off is not protection.</p></section>',
 '<section id="shows"><h2>What the affair shows, if his account is right</h2><p><b>The power of the attack came from protections that exist for women. Here they were used to attack and not to protect.</b> That is the one thing the author most wants people to see.</p><p>Those protections are right to exist: that a complaint is taken seriously, that a person can be stood aside while it is looked at, that the one complaining is shielded. Each of them is also a source of force, and whoever holds it can point it. Steele-John said the same thing in his own words: processes meant to protect victims, turned into weapons.</p><p>The author is not arguing for making anything more dangerous for women. Nobody is. The answer is not to take these protections away, and not to punish people for using them. But they are being misused, and that cannot be ignored. Ignoring it has hurt at least one person, and it is certain there are more.</p><p>Silence and obfuscation are a form of support for the misuse. They show that it worked, and that nobody will talk about it. The same goes for the company a party keeps. A party that stands beside someone who has said &quot;kill all men&quot; so often that it has become a catchphrase is taking a stance, exactly as it would be if the words were &quot;kill all women&quot;. If Pauline Hanson stood beside Andrew Tate on an issue about immigration, it would be called out for what it was, and rightly. The test is whether the same is done in the other direction.</p><p>It has been done in one direction. The writer Clementine Ford has, in her own words, tweeted &quot;kill all men&quot;, more than once. On 8 April 2026 she appeared at a media conference in Sydney. David Shoebridge, then the Greens\' foreign affairs spokesperson and now their leader, and Sue Higginson, a Greens member of the New South Wales upper house, stood there with her (<a href="https://www.greenleft.org.au/2026/1451/news/australians-join-biggest-ever-global-sumud-flotilla-gaza">Green Left, 2026</a>). The record is set out under <a href="'+BASE+'positions/#calling-out-ford">other questions</a>.</p><p>Years of saying it did not cost her their company. A party was happy to stand next to one person, and not another. No Australian politician would stand at a microphone beside a man known for &quot;kill all women&quot;. And the same David Shoebridge, six months later, stood a colleague down within two days on a letter from people with no direct knowledge.</p><p>That is not established. If it is right, it shows that an accusation about conduct toward women can be used as a weapon by people who hold power against someone else who holds power. The cost falls on him if he is innocent, and on every woman whose real complaint is then met with suspicion.</p><p>Put plainly, it is not unreasonable to say that he may have been punished for political action, and that the punishment took the form of a gendered personal attack: one that used the fact that he is a man as the weapon. That is a possibility and not a finding. It rests on his own account of the motive, and it will stay a possibility unless someone with direct knowledge says otherwise.</p><p>Whatever the motive turns out to be, the outcome is settled, and it is a kind of punishment that in practice is carried by men. An accusation about conduct toward women gets its force from who it is aimed at. There is no equivalent that could be sent about a woman\'s conduct toward men and have her stood down within two days. The mark it leaves does not wait for a finding and does not lift with one.</p><p>Attacks that use a woman\'s sex against her still happen in public life. The difference is that they are recognised. There is a word for them, people call them out, and the person who makes one usually pays for it. That recognition was hard won, and it is why the cruder versions have mostly gone. An attack that uses a man\'s sex against him has no name yet, and it costs the person who makes it nothing.</p><p>One comparison makes the gap plain. In 2007 a senator called Julia Gillard "deliberately barren". It was a named man, saying it in public. He was condemned and he apologised, she went on to be Prime Minister, and nobody today thinks less of her for it. No one had to keep a 47-page file to protect her from that remark, and no file existed whose leaking could end her career. Steele-John needed one, and it did.</p><p>It also shows what such a letter does to the people it lands on. A leader thirteen days into the job was handed untested claims about a colleague and had two choices: act before anything was established, or be accused of protecting a man. Steele-John had to choose between stepping aside for something not yet put to him and defying his own party. Neither position was fair to the person in it. The ranking marks the leader down for what he did with his choice, and that judgment is open to challenge like any other.</p></section>',
 '<section id="judgment"><h2>The author\'s judgment of what the leader did</h2><p>This section is the author\'s view, stated as his own.</p><p>David Shoebridge did what he thought was right, and he may have followed an accepted process. It was wrong, and it was dishonourable. Steele-John says it was wrong, and the author is listening to the person who says he was the victim.</p><p>Standing a man down is not a neutral act, even when it is described as one. On Steele-John\'s account, the allegations trace in part to a former partner who was abusing him. The charges since laid against her are consistent with that account and do not prove it; she is charged, not convicted. If his account is right, then removing him from his party room and from Parliament handed the person abusing him the power she was reaching for, and the outcome she wanted. A leader can call that caution. It still chose a side.</p><p>We are told that false accusations are rare. Here was a man with a file that existed to give exactly that context. It was not small, and it was not easily made. It held information from many people, and it was meant to be private. It recorded where the party stood on the claims, and the party stood with him. It was made so that he would be protected from harm to the degree that fairness required.</p><p>On "rare": that is what we are told, and the author cannot confirm it. Rare is not impossible. Rare may also be an artefact of what gets counted and what does not. And it is possible that finding the true number and making it public would not be the best action, if the goal is less harm overall. That is a real difficulty, and it needs to be understood rather than settled by assertion in either direction.</p><p>A disabled man then became the target of an attack that used that same document. To do the opposite of what he asked, when the party\'s own finding was what it was, and to let the document work against the purpose it was made for in order to save political face: that is the dishonourable act.</p><p>The party cannot have it both ways about what it knew. It looked at the earlier allegations in 2016, found them not substantiated, and kept him as its senator for ten years. If it believed that finding, it owed him its support when the same matters came back. If it had doubts, it had no business keeping him in place all that time and saying nothing until a newspaper found the file.</p><p>The author expected the leader to stand on his integrity. He had just become leader of a party that had already made its decision about a man in a matter of exactly this kind, the kind this whole site exists to make equal. He made the wrong decision. He did not act with the integrity the author expects from a man in that position of power toward another man being treated unfairly.</p><p>A One Nation senator arguably gave Steele-John more support than his own leader did. Sean Bell, asked about it, said that people deserve due process. People think the author is crazy for where his ranking lands, and it is right there in that contrast: a man standing up for another man, across every line of party, for the right reason. Fairness.</p><p>This is a judgment about an act, and it is why the leader is last in the ranking. It is open to challenge like everything else here, including by him.</p></section>',
 '<section id="character"><h2>Claims about character are not weighed evenly</h2><p>This is how the attack was able to have the effect it had.</p><p>Much of what was put about him was not an act with a date and a witness. It was a description of what kind of man he is: a nickname, a warning said to pass between women, a pattern said to occur in their presence. He said so himself. He called it a "characterisation of me, which tries to assert I am someone I am not", and wrote that "the existence of the nickname itself is the allegation".</p><p>The author holds that those two sentences are at the heart of almost everything that causes inequality for men. A man is described as a kind of person, and the description does the work of an accusation. It is the same move when men are called the problem, when a man who objects is filed under backlash or the manosphere, and when a man who rings for help is handled as a perpetrator. In each case nothing he did is being judged. The label is the allegation.</p><p>A claim about an act can be answered. It happened or it did not, on that day, in front of those people. A claim about character cannot be answered that way. There is no event to disprove, and every denial can be read as what such a man would say.</p><p>Now look at how much weight each claim about character was given.</p><ul><li><b>Against him:</b> a description from seven people with no direct knowledge. He was out of his party room in two days.</li><li><b>For him:</b> the party\'s own finding that earlier allegations were not substantiated, ten years of work as its senator, and a police charge against the person he says abused him. None of it changed what was done.</li><li><b>Against a woman, for comparison:</b> her own words, on the record and repeated, about killing men. They cost her nothing with the people standing beside her.</li></ul><p>The same kind of evidence is being given a different weight depending on who it is about. Said of a man, a secondhand description is treated as close to proof. Said by a woman in her own voice, the words are set aside in favour of an assumption about what she is really like. Until those are weighed on one scale, an accusation of this kind does not need to be true to work.</p></section>',
 '<section id="cost"><h2>What it costs to answer</h2><p>The letter was three pages long. It came from seven people, none of whom had direct knowledge of what it described.</p><p>Answering it has so far taken a six-page public statement, an independent inquiry, a police case, and his absence from Parliament since October.</p><p>And this is the second time. In 2016 the party looked at the earlier allegations and found them not substantiated. Ten years later the same matters came back as though nothing had been found. A finding in his favour did not close the question then, and there is no reason to expect the next one to close it now. Whatever the inquiry decides, he will carry a question mark for the rest of his life.</p><p>That is the point he was making, and it is hard to imagine a clearer case of it. Passing on an accusation you did not witness takes very little. Settling one takes a great deal, and it may not be possible at all. If this is what happens to a senator with a party finding and a police charge on his side, it is worse for a man with neither.</p><p>The author wants truth and fairness, and a safe and equal society. A system in which the effort to raise something and the effort to answer it are this far apart cannot deliver those, even if false accusations are rare.</p></section>',
 '<section id="silence"><h2>What the silence means</h2><p>Nothing on this page shows who was behind the letter. That absence should not be read as showing that nobody was, or that there is nothing to find. It has to be weighed together with why it is absent.</p><p>In this affair, the people who would know cannot speak. The seven signatories are not named. The party\'s process is confidential. The inquiry has not reported, and it is not certain its findings will be published in full. Anyone who named a person without proof would risk a defamation claim. So the public record has a hole in it, and the hole is made by rules. It is not made by there being nothing there.</p><p>That is why a woman who wants him heard could only ask the question, who benefits if he is absent, and could not answer it. The author cannot answer it either, and this page does not try. Nobody can say. That is the point being made, and it is the only one.</p><p>A hole carries information about its edges. It shows exactly where speech stops. It does not show what is inside, and this page does not claim to know.</p><p>The silence hides things in both directions. The letter itself says there were others too afraid of backlash to sign it. A process in which the accused, the people accusing and the people watching are all unable to speak cannot do justice to any of them. The harm that results is not aimed by anyone, and it does not fall evenly.</p><p>This is one reason the author puts so much weight on free speech, and why he sees the two subjects as linked. He does not feel safe or free writing criticism of this kind: a page like this one risks being given a label that has nothing to do with what it says. The ranking sets out the mechanism he is worried about, in <a href="'+BASE+'#criticism">what happens to criticism</a> and <a href="'+BASE+'#laws">the two new laws</a>: criticism of a framework built around one sex is filed as backlash, and the law then penalises what is left up and not what is taken down. That mechanism would fall harder on one sex. Whether anyone intends that is not something this page has shown.</p></section>',
 '<section><h2>What would change this page</h2><ul><li>The findings of the inquiry, whichever way they go.</li><li>The outcome of the charges against his former partner.</li><li>Any evidence of who wrote or leaked the letter, from someone with direct knowledge.</li></ul></section>',
 f'<footer>Sources: ABC, 15, 16 and 18 October 2026; SBS, 19 October 2026; Guardian Australia, 18 October 2026; Crikey, 19 October 2026; News24; reports of the charges in early November 2026. Links are with the <a href="{BASE}#sources">ranking\'s sources</a>.</footer></div>']
KEEP=('What happened, in order','Each claim, and how far it is supported','Looked for and not found','What he said','What would change this page')
facts=[x for x in sb if '<h2>' not in x and '<h2 ' not in x or any('<h2>'+k in x for k in KEEP)]
comm=[x for x in sb if ('<h2>' in x or '<h2 ' in x) and not any('<h2>'+k in x for k in KEEP)]
(HERE/'steele-john'/'index.html').write_text(page('Fairness Ticket: the Steele-John affair','What happened to Senator Jordon Steele-John in October 2026, with each claim given exactly the support it has.',BASE+'steele-john/','\n'.join(facts)))
cpage=['<div class="wrap">','<section><div class="eyebrow">Fairness Ticket 2026 · one case · commentary</div><h1>The Steele-John affair: the author\'s commentary</h1><p class="lede">The author\'s reading of what the affair shows. The facts, with their levels of support, are on <a href="'+BASE+'steele-john/">the main page for this case</a>.</p></section>']+comm+['<footer>This page is archived and is no longer being added to.</footer></div>']
cp=page('Fairness Ticket: Steele-John commentary','The author\'s commentary on the Steele-John affair, archived.',BASE+'steele-john/commentary/','\n'.join(cpage))
cp=cp.replace('</head>','<style>blockquote{margin:0;padding:.7rem 1rem;border-left:4px solid var(--muted);background:var(--surface);max-width:68ch;font-style:italic}</style></head>',1)
(HERE/'steele-john'/'commentary'/'index.html').write_text(archived(cp,'This is the author\'s commentary on the Steele-John affair, as it stood on 30 November 2026.'))
print('built steele-john/')
