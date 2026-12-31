## Email account

SENDING (Rory, 31 Dec 2026): nothing new goes out until Monday 4 January 2027. Until then, answer people who write to us and gather leads (ops/LEADS.md). From then on follow ops/SEND.md. It wins over every email template, number, reminder rule and order of work below.
All Wattwell mail goes through the Composio Gmail account "portfolio" (id gmail_tret-talbot), sending as rory@wattwell.co.uk. COMPOSIO_SEARCH_TOOLS (session generate_id true) once, then COMPOSIO_MULTI_EXECUTE_TOOL with account "gmail_tret-talbot": GMAIL_FETCH_EMAILS, GMAIL_SEND_EMAIL (from_email "rory@wattwell.co.uk", include_signature false, plain text, bcc ["wattwellguide@gmail.com"]), GMAIL_SEND_EMAIL with subject "Re: <thread subject>" (never GMAIL_REPLY_TO_THREAD: it shows Rory's surname; see ops/WEB.md), GMAIL_CREATE_EMAIL_DRAFT (first line "[NEEDS RORY: reason]"). The sender name shows as "Rory".
That inbox also holds the other sites' mail. Only touch mail sent to or from rory@wattwell.co.uk: queries like "to:rory@wattwell.co.uk newer_than:3d" and "from:rory@wattwell.co.uk". Never use the built-in Gmail tools.
Old threads that started from wattwellguide@gmail.com stay there: reply and chase in that thread from that account (Composio account id gmail_strany-bena). Check both inboxes every run.

## How many a day
ops/SEND.md says how many, in what order and when they go up. The older numbers and the rule about always hitting a daily target are gone (31 Dec 2026). A good email matters more than another email.
