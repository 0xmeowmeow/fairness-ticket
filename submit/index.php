<?php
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
?><!doctype html>
<html lang="en-AU"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fairness Ticket submissions — meow-meow.io</title><meta name="description" content="Send evidence, corrections or arguments for the Fairness Ticket ranking to be evaluated.">
<link rel="canonical" href="https://meow-meow.io/fairness-ticket/submit/">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* Layout: one reading column; the ranking is a ballot-paper list (numbered boxes, party tab, score bar) shown before the rule that explains it. */
:root{
  --bg:#f6f7f9; --surface:#ffffff; --fg:#161a22; --muted:#566070; --line:#d5dae2; --accent:#3b2f8f; --accent-soft:#e9e6f7;
  --grn:#2c8a3c; --on:#d9661c; --alp:#c22d3a; --lib:#2759b0; --nat:#a8820f; --ind:#1d8f8c; --track:#e6e9ee;
  --display:"Bricolage Grotesque","Segoe UI",system-ui,sans-serif;
  --body:"IBM Plex Sans","Segoe UI",system-ui,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;
}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){
  --bg:#12151b; --surface:#1a1e27; --fg:#e8ebf1; --muted:#9aa5b5; --line:#303746; --accent:#a99cf5; --accent-soft:#262347;
  --grn:#58c06a; --on:#f08c45; --alp:#ee6470; --lib:#6f9bea; --nat:#d9b23a; --ind:#4cc4c0; --track:#2a303c; color-scheme:dark } }
:root[data-theme="dark"]{
  --bg:#12151b; --surface:#1a1e27; --fg:#e8ebf1; --muted:#9aa5b5; --line:#303746; --accent:#a99cf5; --accent-soft:#262347;
  --grn:#58c06a; --on:#f08c45; --alp:#ee6470; --lib:#6f9bea; --nat:#d9b23a; --ind:#4cc4c0; --track:#2a303c; color-scheme:dark }
body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--body);font-size:16px;line-height:1.6}
.wrap{max-width:820px;margin:0 auto;padding-block:2.5rem 4rem;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:2.75rem}
section{display:flex;flex-direction:column;gap:.9rem;min-width:0}
h1{font-family:var(--display);font-weight:700;font-size:clamp(1.9rem,6vw,3rem);line-height:1.08;margin:0;text-wrap:balance}
h2{font-family:var(--display);font-weight:700;font-size:1.5rem;line-height:1.2;margin:0;text-wrap:balance}
h3{font-family:var(--display);font-weight:500;font-size:1.12rem;margin:.6rem 0 0}
p{margin:0;max-width:68ch}
.eyebrow{font-family:var(--mono);font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.lede{font-size:1.12rem}
a{color:var(--accent)}
a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
abbr{text-decoration:underline dotted;text-underline-offset:3px;cursor:help}
a.term{color:inherit;text-decoration:none}
.note{font-size:.88rem;color:var(--muted)}
.how{font-size:.88rem;color:var(--muted);border-left:3px solid var(--line);padding-left:.75rem}
/* ballot list */
.ballot{background:var(--surface);border:1px solid var(--line);display:flex;flex-direction:column}
.row{display:grid;grid-template-columns:2.4rem minmax(0,1fr) 9rem 3rem;gap:.35rem .8rem;align-items:center;padding:.6rem .8rem;border-bottom:1px solid var(--line);border-left:6px solid var(--pc)}
.row:last-child{border-bottom:0}
.box{width:2.1rem;height:2.1rem;border:2px solid var(--fg);display:grid;place-items:center;font-family:var(--mono);font-weight:500;font-size:1rem}
.who{min-width:0}
.who b{font-weight:600}
.who span{display:block;font-size:.84rem;color:var(--muted)}
.bar{height:.7rem;background:var(--track)}
.bar i{display:block;height:100%;background:var(--pc)}
.sc{font-family:var(--mono);font-variant-numeric:tabular-nums;text-align:right;font-weight:500}
.why{grid-column:2 / -1;font-size:.86rem;color:var(--muted)}
.grn{--pc:var(--grn)} .on{--pc:var(--on)} .alp{--pc:var(--alp)} .lib{--pc:var(--lib)} .nat{--pc:var(--nat)} .ind{--pc:var(--ind)}
.key{display:flex;flex-wrap:wrap;gap:.4rem 1rem;font-size:.84rem;color:var(--muted)}
.key span::before{content:"";display:inline-block;width:.7rem;height:.7rem;background:var(--pc);margin-right:.4rem;vertical-align:-1px}
@media (max-width:560px){ .row{grid-template-columns:2.4rem minmax(0,1fr) 3rem} .bar{grid-column:2 / -1;grid-row:2} .why{grid-row:3} }
.rule{background:var(--accent-soft);border-left:6px solid var(--accent);padding:1rem 1.1rem;font-family:var(--display);font-size:1.25rem;line-height:1.35;font-weight:500}
.tw{overflow-x:auto;border:1px solid var(--line);background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:.88rem}
th,td{padding:.5rem .65rem;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
tr:last-child td{border-bottom:0}
th{font-weight:600;font-size:.8rem;color:var(--muted)}
td.n,th.n{text-align:right;font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}
td.t{font-weight:600}
ul{margin:0;padding-left:1.2rem;max-width:68ch;display:flex;flex-direction:column;gap:.45rem}
dl{margin:0;display:grid;gap:.8rem}
dt{font-weight:600}
dd{margin:0;color:var(--muted);max-width:68ch}
.party{border-top:2px solid var(--pc);padding-top:.7rem;display:flex;flex-direction:column;gap:.55rem}
.party h3{margin:0}
.party h3 .n{font-family:var(--mono);font-weight:400;color:var(--muted);font-size:.95rem}
blockquote{margin:0;padding:.7rem 1rem;border-left:4px solid var(--muted);background:var(--surface);max-width:68ch;font-style:italic}
footer{font-size:.84rem;color:var(--muted);border-top:1px solid var(--line);padding-top:1rem}
.btn{display:inline-block;background:var(--accent);color:var(--bg,#fff);padding:.6rem 1rem;text-decoration:none;font-weight:600;border-radius:2px}.btn:hover{opacity:.9}.blk{border:1px solid var(--line);background:var(--surface);margin:.4rem 0;max-width:68ch}.blk summary{cursor:pointer;display:flex;gap:1rem;align-items:baseline;padding:.6rem .9rem}.blk .num{font-family:var(--mono);font-weight:600}.blk .cnt{color:var(--muted);font-size:.88rem}.blk ul{margin:0;padding:.2rem .9rem .7rem 2rem}.person ul{max-width:68ch}.cols{columns:14rem;list-style:none;padding:.4rem .9rem .8rem!important;font-size:.9rem}.quad{width:auto;margin:.3rem 0;font-size:.85rem}.quad td,.quad th{padding:.15rem .7rem}.person .src{color:var(--muted);font-size:.88rem}.person h3 .n{font-family:var(--mono);margin-left:.5rem}</style>
<style>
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
</style><style>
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
</style></head><body>
<div class="wrap">
<section><div class="eyebrow">Fairness Ticket 2026 · submissions</div>
<?php if ($sent): ?>
<h1>Received</h1>
<div class="ok"><p>Your reference is <b><?= $h($id) ?></b>. Keep it: the decision will be listed under that reference, not under your name.</p></div>
<p>It has gone privately to the author. When a decision is made it is posted on the <a href="https://meow-meow.io/fairness-ticket/decisions/">decisions page</a>.</p>
<p class="note"><a href="https://meow-meow.io/fairness-ticket/">Back to the ranking</a></p>
</section>
<?php else: ?>
<h1>Submit something for evaluation</h1>
<p class="lede">If the ranking is missing evidence, has a fact wrong, leaves someone out, or weighs something badly, send it here.</p>
<p><b>One rule on relevance.</b> This site makes one point: men's and women's lives should be valued equally, and an office for men, next to the Office for Women, is the ask. A submission that does not address that point directly is declined as not relevant. The author holds himself to the same rule.</p>
<p class="note"><a href="https://meow-meow.io/fairness-ticket/">Back to the ranking</a> · <a href="https://meow-meow.io/fairness-ticket/decisions/">Decisions so far</a></p>
</section>
<section><h2>What happens to it</h2>
<ul>
  <li>It goes privately to the author. It is not published by sending it.</li>
  <li>It is weighed by the same rule as everything on the page: can it be checked, and would the judgment be the same with the sexes swapped. Evidence that lowers a favoured score is weighed the same as evidence that raises one.</li>
  <li>The decision is posted on the <a href="https://meow-meow.io/fairness-ticket/decisions/">decisions page</a>: added, not added, or still being considered. If it is added, the change shows in the <a href="https://meow-meow.io/fairness-ticket/changes/">change record</a>.</li>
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
</div><script src="/lightbox.js" defer></script>
</body></html>
