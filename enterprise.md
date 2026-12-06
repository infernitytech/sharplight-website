---
layout: enterprise
title: "Sharplight Server: AI on your own hardware"
headline: Own your AI. On your hardware. At top speed.
lead: >-
  Sharplight Server runs language, speech and vision models for your whole organization on servers you control. It is
  built on one of the fastest inference engines we measured and works with GPUs from any vendor.
description: >-
  Sharplight Server from Infernity Technologies GmbH: on-premise AI for organizations on your own GPUs from any vendor.
  Data stays in your network. OpenAI-compatible APIs, clustering, sign-in and tenancy, plus hardware and consulting.
permalink: /enterprise/
status: Early access
scripts: [licensing.js]
hero_points:
  - Your data stays in your network
  - OpenAI- and Anthropic-compatible APIs
  - NVIDIA, AMD and Intel GPUs
  - Licensed per GPU memory and user, no token fees
closing:
  title: Let's talk about your AI on your hardware
  text: >-
    Tell us which models you have in mind, how many people will use them, and what hardware you have or plan. We
    answer with a concrete proposal and a written quote: software, hardware, or both.
---
<section class="section" aria-labelledby="benefits"><div class="wrap">
  <p class="eyebrow">Why Sharplight Server</p>
  <h2 id="benefits">Everything your organization needs to run AI in-house</h2>
  <div class="benefits">
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="bolt" %}</span>
      <h3>More from every GPU</h3>
      <p>One of the fastest inference engines we measured, so each GPU serves more people. Fewer GPUs for the same load, and no per-token fees.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="lock" %}</span>
      <h3>Your data stays with you</h3>
      <p>Prompts, documents and answers are processed on your servers. No external AI provider, no transfer to a third country. Designed for GDPR compliance: <a href="{{ '/enterprise/gdpr/' | relative_url }}">data protection with Sharplight Server</a>.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="chip" %}</span>
      <h3>No GPU vendor lock-in</h3>
      <p>Runs on NVIDIA, AMD and Intel GPUs. Choose hardware by price and availability, and keep the servers you already have.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="layers" %}</span>
      <h3>One platform for text, speech and vision</h3>
      <p>Chat, embeddings and reranking, speech to text, text to speech, live spoken conversations, image understanding and classification, all on the same servers.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="server" %}</span>
      <h3>From one server to a cluster</h3>
      <p>Start with one machine. Add more and they join as equals. Models are placed by GPU memory, copied from node to node and fail over to other nodes. Upgrades roll through machine by machine.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="code" %}</span>
      <h3>Works with the apps you have</h3>
      <p>OpenAI- and Anthropic-compatible endpoints: existing clients change the base URL and the key. Tools and MCP servers run with approval and an egress policy.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="key" %}</span>
      <h3>Built for organizations</h3>
      <p>Isolated spaces per department or client. Sign-in through Active Directory / LDAP, Kerberos, OpenID Connect or SAML with multi-factor authentication. Roles, API keys, quotas, usage records and an audit log.</p>
    </div>
    <div class="benefit">
      <span class="ico" aria-hidden="true">{% include icon.html name="chat" %}</span>
      <h3>Help from the people who build it</h3>
      <p>We size your hardware, plan the rollout and connect Sharplight to your systems. You talk to the engineers who write the engine.</p>
    </div>
  </div>
</div></section>

<section class="section section-alt" id="proof" aria-labelledby="proof-title"><div class="wrap">
  <p class="eyebrow">Performance</p>
  <h2 id="proof-title">Measured in the open</h2>
  <p class="lead">Every engine runs the same model files on the same GPU with the same procedure, and every number is published with its method.</p>
  {% include benchmark-proof.html chart=false %}
</div></section>

<section class="section" aria-labelledby="how"><div class="wrap">
  <p class="eyebrow">How it works</p>
  <h2 id="how">Equal nodes, one model store, standard endpoints</h2>
  <div class="diagram">
  <svg class="cluster-svg dia-wide" viewBox="0 0 880 340" role="img" aria-labelledby="dia-t dia-d">
    <title id="dia-t">How Sharplight Server works</title>
    <desc id="dia-d">Staff use the chat in the browser and applications call OpenAI- or Anthropic-compatible endpoints, signed in through the organization's directory. Any load balancer spreads requests over equal nodes. Each node runs models on its GPUs. A model is installed once from the signed model feed, and the nodes copy its files from each other. PostgreSQL holds the shared state.</desc>
    <defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" class="arrow-head"/></marker></defs>
    <rect class="n" x="10" y="30" width="200" height="70" rx="10"/><text x="26" y="60">Staff</text><text class="s" x="26" y="82">Chat in the browser</text>
    <rect class="n" x="10" y="135" width="200" height="70" rx="10"/><text x="26" y="165">Your applications</text><text class="s" x="26" y="187">OpenAI / Anthropic API</text>
    <rect class="n" x="10" y="240" width="200" height="70" rx="10"/><text x="26" y="270">Your sign-in</text><text class="s" x="26" y="292">AD · LDAP · OIDC · SAML</text>
    <line x1="210" y1="65" x2="262" y2="160" marker-end="url(#arr)"/>
    <line x1="210" y1="170" x2="262" y2="170" marker-end="url(#arr)"/>
    <line x1="210" y1="275" x2="262" y2="180" marker-end="url(#arr)"/>
    <rect class="n" x="265" y="135" width="140" height="70" rx="10"/><text x="281" y="165">Load balancer</text><text class="s" x="281" y="187">any you use</text>
    <line x1="405" y1="160" x2="455" y2="70" marker-end="url(#arr)"/>
    <line x1="405" y1="170" x2="455" y2="170" marker-end="url(#arr)"/>
    <line x1="405" y1="180" x2="455" y2="270" marker-end="url(#arr)"/>
    <rect class="a" x="458" y="30" width="200" height="70" rx="10"/><text x="474" y="60">Node</text><text class="s" x="474" y="82">GPUs · models · endpoints</text>
    <rect class="a" x="458" y="135" width="200" height="70" rx="10"/><text x="474" y="165">Node</text><text class="s" x="474" y="187">GPUs · models · endpoints</text>
    <rect class="a" x="458" y="240" width="200" height="70" rx="10"/><text x="474" y="270">Node</text><text class="s" x="474" y="292">GPUs · models · endpoints</text>
    <path class="dash" d="M500 100 V135 M500 205 V240" marker-start="url(#arr)" marker-end="url(#arr)"/>
    <text class="s" x="512" y="122">model files, node to node</text>
    <rect class="n" x="700" y="30" width="170" height="70" rx="10"/><text x="716" y="60">Model feed</text><text class="s" x="716" y="82">signed, installed once</text>
    <line x1="700" y1="65" x2="662" y2="65" marker-end="url(#arr)"/>
    <rect class="n" x="700" y="135" width="170" height="70" rx="10"/><text x="716" y="165">PostgreSQL</text><text class="s" x="716" y="187">shared state</text>
    <line x1="700" y1="170" x2="662" y2="170"/>
    <line x1="700" y1="190" x2="662" y2="265"/>
    <line x1="700" y1="150" x2="662" y2="80"/>
  </svg>
  <svg class="cluster-svg dia-tall" viewBox="0 0 360 410" role="img" aria-labelledby="dia2-t dia2-d">
    <title id="dia2-t">How Sharplight Server works</title>
    <desc id="dia2-d">Staff, applications and the organization's sign-in reach equal nodes through any load balancer. The nodes copy model files from each other; a model is installed once from the signed model feed. PostgreSQL holds the shared state.</desc>
    <defs><marker id="arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" class="arrow-head"/></marker></defs>
    <rect class="n" x="4" y="6" width="110" height="56" rx="9"/><text x="14" y="30">Staff</text><text class="s" x="14" y="49">browser chat</text>
    <rect class="n" x="125" y="6" width="110" height="56" rx="9"/><text x="135" y="30">Applications</text><text class="s" x="135" y="49">OpenAI API</text>
    <rect class="n" x="246" y="6" width="110" height="56" rx="9"/><text x="256" y="30">Sign-in</text><text class="s" x="256" y="49">AD · OIDC · SAML</text>
    <line x1="59" y1="62" x2="150" y2="104" marker-end="url(#arr2)"/><line x1="180" y1="62" x2="180" y2="104" marker-end="url(#arr2)"/><line x1="301" y1="62" x2="210" y2="104" marker-end="url(#arr2)"/>
    <rect class="n" x="100" y="106" width="160" height="50" rx="9"/><text x="116" y="128">Load balancer</text><text class="s" x="116" y="146">any you use</text>
    <line x1="150" y1="156" x2="59" y2="204" marker-end="url(#arr2)"/><line x1="180" y1="156" x2="180" y2="204" marker-end="url(#arr2)"/><line x1="210" y1="156" x2="301" y2="204" marker-end="url(#arr2)"/>
    <rect class="a" x="4" y="206" width="110" height="60" rx="9"/><text x="14" y="230">Node</text><text class="s" x="14" y="250">GPUs · models</text>
    <rect class="a" x="125" y="206" width="110" height="60" rx="9"/><text x="135" y="230">Node</text><text class="s" x="135" y="250">GPUs · models</text>
    <rect class="a" x="246" y="206" width="110" height="60" rx="9"/><text x="256" y="230">Node</text><text class="s" x="256" y="250">GPUs · models</text>
    <path class="dash" d="M114 236 H125 M235 236 H246"/>
    <text class="s" x="180" y="290" text-anchor="middle">files copied node to node</text>
    <line x1="59" y1="342" x2="59" y2="270" marker-end="url(#arr2)"/>
    <line x1="301" y1="342" x2="301" y2="268"/>
    <rect class="n" x="4" y="344" width="170" height="56" rx="9"/><text x="14" y="368">Model feed</text><text class="s" x="14" y="387">signed, installed once</text>
    <rect class="n" x="186" y="344" width="170" height="56" rx="9"/><text x="196" y="368">PostgreSQL</text><text class="s" x="196" y="387">shared state</text>
  </svg>
  </div>
  <ol class="steps">
    <li><strong>Install on your servers.</strong> Linux or Windows Server. A setup wizard takes you from first start to a working system; a single machine brings its own embedded database.</li>
    <li><strong>Add models.</strong> Open models such as Llama, Qwen, Gemma and Mistral come from a tested, signed model feed. The cluster places them by GPU memory, and the nodes copy the files from each other, checked piece by piece.</li>
    <li><strong>Connect people and applications.</strong> Each space gets its own endpoints, keys and limits, and staff get a chat in the browser. Health endpoints, Prometheus metrics and an audit log keep operations visible.</li>
  </ol>
</div></section>

<section class="section section-alt" aria-labelledby="compare"><div class="wrap">
  <p class="eyebrow">Open source and Server</p>
  <h2 id="compare">When the free engine is enough, and when you want Server</h2>
  <div class="table-scroll"><table class="table compare">
    <thead><tr><th scope="col"></th><th scope="col">Sharplight engine and Studio</th><th scope="col">Sharplight Server</th></tr></thead>
    <tbody>
      <tr><th scope="row">For</th><td>One application or one desktop</td><td>Your whole organization</td></tr>
      <tr><th scope="row">Machines</th><td>One</td><td>One to many, as a cluster</td></tr>
      <tr><th scope="row">Sign-in</th><td>API keys</td><td>AD / LDAP, Kerberos, OIDC, SAML, MFA, roles</td></tr>
      <tr><th scope="row">Separation</th><td>None</td><td>Isolated spaces with their own models, keys, quotas and data</td></tr>
      <tr><th scope="row">Chat for staff</th><td>Studio on each desktop</td><td>In the browser, with tools and attachments</td></tr>
      <tr><th scope="row">Operations</th><td>None</td><td>Metrics, traces, audit log, rolling upgrades</td></tr>
      <tr><th scope="row">License</th><td>MIT, free</td><td>Commercial, with a free Community edition (<a href="#licensing">licensing</a>)</td></tr>
    </tbody>
  </table></div>
  <p class="small muted">Nothing in the open-source products requires a contract. Server is built on the same engine.</p>
</div></section>

{% include licensing.html %}

<section class="section" aria-labelledby="offer"><div class="wrap">
  <p class="eyebrow">What you get</p>
  <h2 id="offer">Software, hardware and consulting, each on its own or together</h2>
  <div class="grid">
    <div class="card">
      <span class="ico" aria-hidden="true">{% include icon.html name="server" %}</span>
      <h3>Software</h3>
      <p><strong>Sharplight Server</strong> for Linux and Windows Server: cluster, spaces, sign-in, model management, chat and APIs.</p>
    </div>
    <div class="card">
      <span class="ico" aria-hidden="true">{% include icon.html name="chip" %}</span>
      <h3>Hardware</h3>
      <p>Inference servers sized for your models and users, delivered with Sharplight installed and tested. Optional: Server runs on your own machines.</p>
    </div>
    <div class="card">
      <span class="ico" aria-hidden="true">{% include icon.html name="sparkle" %}</span>
      <h3>Consulting</h3>
      <p>Use cases, model choice, capacity planning, rollout and integration into your systems, so you buy what you need.</p>
    </div>
  </div>
</div></section>

<section class="section section-alt" aria-labelledby="faq"><div class="wrap faq-wrap">
  <p class="eyebrow">FAQ</p>
  <h2 id="faq">Questions decision makers ask</h2>
  <div class="faq">
    <details><summary>Can we use Sharplight Server today?</summary>
      <p>Sharplight Server is in early access with a small number of organizations. Write to us and we will tell you what fits your case. We do not announce dates we cannot keep.</p></details>
    <details><summary>What does Sharplight Server cost?</summary>
      <p>A license counts GPU memory in capacity units of 16 GB and the people who sign in; there are no fees per token or request. Standard costs {% include eur.html n=site.data.licensing.prices.standard.cu_month %} per capacity unit and {% include eur.html n=site.data.licensing.prices.standard.user_month %} per user per month, billed yearly, with a minimum of {% include eur.html n=site.data.licensing.prices.standard.min_year %} a year; Enterprise starts at {% include eur.html n=site.data.licensing.prices.enterprise.min_year %} a year. These list prices apply from general availability; Server is in development until then. The Community edition is free for one node with two GPUs and ten users, also in production. <a href="#prices">See the price list and calculate your yearly price</a>.</p></details>
    <details><summary>What happens if we use more than we licensed?</summary>
      <p>Your administrators see a warning in the console and the audit log. Nothing stops: models keep answering. At renewal we settle the difference using the counts your console shows. Nothing is reported to us automatically.</p></details>
    <details><summary>Does any of our data leave our network?</summary>
      <p>No. Models run on your servers and no external AI provider is involved. The license is a signed file that is checked locally, with no call home.</p></details>
    <details><summary>How does Sharplight Server help us with the GDPR?</summary>
      <p>You stay the controller and nothing is sent to us, so we are not a processor unless you give us access for support. In the product, administrators erase users, users export their conversations, and you set the retention of chats and the audit log. <a href="{{ '/enterprise/gdpr/' | relative_url }}">Data protection with Sharplight Server</a> lists what is stored, the security measures and what you do as the operator; a data processing agreement and a TOM annex are available on request.</p></details>
    <details><summary>Do we need NVIDIA GPUs?</summary>
      <p>No. Sharplight runs on NVIDIA, AMD and Intel GPUs, so you can buy by price and availability or use what you already have.</p></details>
    <details><summary>Will our existing applications work with it?</summary>
      <p>Most will. The endpoints speak the OpenAI and Anthropic APIs, so a client that works with those changes its base URL and key.</p></details>
    <details><summary>Which models can we run?</summary>
      <p>Current open models such as Llama, Qwen, Gemma and Mistral for chat, plus embedding, reranking, speech and vision models. The engine's <a href="{{ '/models/' | relative_url }}">model list</a> shows what has been checked and how.</p></details>
    <details><summary>What do we need to run it?</summary>
      <p>One or more Linux or Windows Server machines with GPUs. A single machine needs nothing else. A cluster uses PostgreSQL as its only infrastructure dependency and works behind any load balancer.</p></details>
    <details><summary>Do we have to buy hardware from you?</summary>
      <p>No. Software, hardware and consulting are each available on their own.</p></details>
    <details><summary>How fast is it really?</summary>
      <p>We publish our measurements with the method, the hardware and the model files used: <a href="{{ '/benchmarks/' | relative_url }}">benchmarks</a>.</p></details>
  </div>
</div></section>
