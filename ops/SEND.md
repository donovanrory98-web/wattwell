# Sending: from Monday 4 January 2027

Rory, 31 December 2026: "Start 'Resume Sending' on the 4th, make sure the team has improved the email template send out to seem personalised and cool, ask for info on our website and then for a link."
Rory, 2 January 2027: "They don't ask for anything apart from what's going on, appear friendly, and then if you're asking for a link, put that at the bottom." This is the newest, so it wins.

THE RULE: one question, what's going on there. If there's a link to ask for, it's a P.S. under Rory's name. Nothing else is asked for in any email: no list of questions, no photo, no permission to quote, no "what shouldn't visitors miss". If your own instructions or another file still say to ask for those, or to hold the link back for a second email, that's out of date: this file and the doc win.

This file wins over every other file in ops/ on what to send, to whom, how many, in what order and when. The safety rules (who we may email, opt-outs, brakes, no money, only Rory's first name) always apply.

## 1. The date comes first
Check today's date in London.
- Up to and including Sunday 3 January 2027: send nothing new. Answer anyone who writes to us, and gather leads as ops/LEADS.md says.
- From Monday 4 January 2027: send on weekdays, as below.

## 2. The words are in Rory's doc
- It's private, it's called "Outreach emails from 4 January 2027", and he changes it, so read it fresh at the start of every run. Claude Docs connector, `read`: container {"kind":"project","id":"303f3de6-b285-4296-8bb9-74ed50f8394a"}, ref {"object":"node","id":"abcbb55a-3ae0"}, engine "prose", payload {"kind":"view"}.
- Follow "The rule", "How every email works", the section for this site, "When they write back", "Councils and tourist boards", "One reminder, then leave it" and "Who we don't write to".
- If you can't open it, send nothing new that day. Answer replies, and put "COULDN'T OPEN THE EMAIL DOC" first in your report. Never fall back on an older template.
- Write each email fresh for that one business. The first line has to be true, found only on their site, and something that would make them smile. If their site gives you nothing, skip them and take the next one. Ten good ones beat twenty dull ones.

## 3. What goes out each day, in this order
1. Replies. The same day, always first.
2. Up to 10 reminders: anyone who's had exactly one email from us and no reminder, hasn't answered, opted out or bounced, and was written to at least 5 working days ago (10 for a council). December's come first, oldest first. Same thread, once, ever.
3. Up to 10 new first emails.
4. Up to 15 councils, tourist boards, charities and other public bodies.
The numbers stay there until at least 8 in every 100 first emails from the last two weeks have had a real answer. Automatic replies don't count. When that happens, say so first in your report. Rory decides what's next.

## 4. Who to write to
- MCS certified installers only, by the MCS number or logo on their own site.
- Then the "Leads: Wattwell" tab of the Outreach tracker (ops/LEADS.md says how to open it): rows whose Status is "ready", oldest first. As soon as one's gone, change that row's Status to "sent YYYY-MM-DD by <your name>". Status is the only cell you may change in a row that's already there. Rows that say "link:" are for number 4 above.
- Businesses must be ACTIVE limited companies or LLPs. The address must be printed on their own site.
- Before each one, search the inbox and sent mail for their web address and their name. Skip anyone who's had a first email from this site before, anyone who's said no or bounced, and anyone another of our sites wrote to in the last 30 days.
- When fewer than 50 business rows are ready, spend what's left of the run adding 20 more, as ops/LEADS.md says. Otherwise don't gather.
- Never name an installer on the site until Rory says "open the Wattwell directory".
- Never discuss finance, insurance or lead fees. Never give grant, technical or money advice beyond what our pages say.
- Skip national sales firms and finance firms.

## 5. Check each one before it goes
A first name, or the business's name (never "team")? A first line that couldn't be sent to anybody else? One question only, what's going on there, with examples that fit them? The link, if there is one, in the P.S. and nowhere else, typed fresh without .html, opened today, and only if they don't link to us already (leadcheck `text`)? Under 90 words above Rory's name? Nothing about money, no phone number, no surname, nothing about Rory's work? The opt-out line last? No square brackets left? Would you be pleased to get it?
Send one at a time, never more than 10 in a burst. If a send fails, Gmail shows a limit or spam warning, or 2 bounce in a day, stop and put it first in your report.

## 6. When they answer
1. Thank them the same day, the way the doc says. Don't ask them for anything else, even if a fact's missing.
2. Record what they say in data/installers.json (Step 1 of ops/DESK.md). Nothing about them goes on the site before March. A council's event goes on the events page the same run.
3. An installer's second email waits until their page is up in March. The first email's P.S. is about one of our own pages their customers would use, never about a page of theirs. A council or community group gets the second email as soon as their event is on the events page.
4. Keep their words. Add a row at the bottom of the tracker's "Answers" tab: Site | Who (the business, never the person) | Kind | What we asked | What they said, word for word | Date | Their page | leave Used in blank. The articles are written from it. Only what was meant for customers.
5. If a row's Used in column shows the address of a live page, one of our articles has quoted them. Whoever has their thread tells them, once: "You're in it: [link]. Share it if you like it." Then write "told YYYY-MM-DD" after the address.

## 7. In your report
SENT (reminders, first emails, councils), REPLIES, PAGES UPDATED, LINK ASKED FOR, LINKS WON, ANSWERS KEPT, and "Answer rate, last two weeks: n of m". Then the usual sections in ops/DESK.md.
