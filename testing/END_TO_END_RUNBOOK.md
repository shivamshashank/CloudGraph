# Runbook: from a Linux server to a diagnosis

Every command in order: deploy, connect an LLM, break something and let CloudGraph diagnose it.
This tests the live app. The experiment runs without a cluster, see
[experiment/README.md](../experiment/README.md).

**Prerequisites:** SSH access to a Linux server (Ubuntu/Debian assumed —
substitute your distro's package manager if not) with `sudo`, reachable
from wherever you're running these commands from. Any real or virtual
Linux machine works — bare metal, a cloud VM, or a local VM — nothing
below is tied to a specific hypervisor or provider.

**Two things that will bite you if skipped** (both already cost real time
this project):

1. **Local uncommitted changes aren't on any remote yet.** If you have
   working-tree changes, `git clone` from GitHub/GitLab right now would get
   you the *old* code. **Don't clone — copy this exact working directory to
   the server** (Step 1) unless you know everything you need is already
   pushed.
2. **The published `ghcr.io/shivamshashank/cloudgraph-*:latest` images are
   stale** (built before today, from whatever was last pushed — not your
   latest local fixes). `cloudgraph deploy` will happily pull and run them
   with no error. **You must build fresh images locally on the server and
   load them in** (Step 4) or you'll be debugging bugs you already fixed,
   again, on the server.

---

## 0. On your local machine — nothing to run yet, just know the path

Repo root on this machine, e.g.: `~/CloudGraph`
(substitute your actual path throughout).

---

## 1. Copy the current source onto the server

From your **local machine**, not the server:

```bash
rsync -avz --progress \
  --exclude='.venv' --exclude='node_modules' --exclude='__pycache__' \
  --exclude='.git' \
  /path/to/CloudGraph/ \
  <user>@<server>:~/CloudGraph/
```

Substitute `<user>@<server>` with your actual SSH target. Everything from
here runs **on the server** (`ssh <user>@<server>`) unless marked
otherwise.

---

## 2. Install prerequisites (on the server)

```bash
sudo apt-get update
sudo apt-get install -y docker.io kubectl golang-go git python3 rsync
sudo usermod -aG docker "$USER" && newgrp docker
```

(No Python venv needed for `testing/intensive/`'s scripts — they only need
stdlib-only `python3`. A venv IS needed for
`testing/verify/run_verification.sh`.)

---

## 3. Build the CLI from this exact source

```bash
cd ~/CloudGraph
go build -o cloudgraph ./cmd/cloudgraph
```

This embeds today's Helm chart changes (`deployments/helm/cloudgraph/`) —
that's why it must be built from the rsynced tree, not `go install` from a
release tag.

---

## 4. Deploy CloudGraph, then swap in fresh images

```bash
cd ~/CloudGraph
sudo ./cloudgraph deploy
```

Follow the prompts (install kubeadm if no cluster detected). Wait for it to
finish — pods will come up running the **stale** ghcr.io images at this
point, that's expected.

Now build and load the real images (kubeadm/containerd, not the `docker`
daemon directly, is what actually runs pods — this imports into
containerd's `k8s.io` namespace so `imagePullPolicy: IfNotPresent`, already
the chart default, finds them locally instead of re-pulling):

```bash
cd ~/CloudGraph

for svc in api:cloudgraph-api ui:cloudgraph-ui \
           agent-orchestrator:cloudgraph-agent-orchestrator \
           investigation-engine:cloudgraph-investigation-engine; do
  dir="${svc%%:*}"; name="${svc##*:}"
  docker build -t "ghcr.io/shivamshashank/${name}:latest" \
    -f "services/${dir}/Dockerfile" "services/${dir}"
  docker save "ghcr.io/shivamshashank/${name}:latest" -o "/tmp/${name}.tar"
  sudo ctr -n k8s.io images import "/tmp/${name}.tar"
done

kubectl rollout restart deployment \
  cloudgraph-api cloudgraph-ui agent-orchestrator investigation-engine \
  -n cloudgraph-system
```

---

## 5. Verify pods healthy

```bash
kubectl get pods -n cloudgraph-system -w
# Ctrl-C once everything shows Running/Ready
```

**If pods are stuck `Unknown`/`NotReady` and the API server refuses
connections** (`kubectl` errors with "connection refused" on :6443): check
whether swap is enabled — kubelet refuses to start with swap on, and some
Linux server/VM images enable swap by default or re-enable it across a
restart:

```bash
sudo swapoff -a
sudo systemctl restart kubelet
# wait ~30s, then re-check
kubectl get nodes
```

This happened once already in real operation on a server set up this exact
way — it's not hypothetical.

---

## 6. Access the UI

```bash
kubectl port-forward -n cloudgraph-system svc/cloudgraph-ui 3000:3000
```

Open `http://<server-ip-or-localhost>:3000` in a browser that can reach the
server (or forward the port again from your local machine over SSH:
`ssh -L 3000:localhost:3000 <user>@<server>`, then browse to
`http://localhost:3000`).

---

## 7. Connect an LLM provider

```bash
cd ~/CloudGraph
kubectl port-forward -n cloudgraph-system svc/cloudgraph-api 8080:8080 &
```

Navigate to **LLM Settings** in the UI (Step 6's port-forward) and enter a
provider (OpenAI, Gemini, Meta or DeepSeek), a valid paid/upgraded-tier
API key, and optionally a model name. Or set it directly over the API
port-forward above:

```bash
curl -s -X POST http://localhost:8080/api/v1/settings \
  -H 'Content-Type: application/json' \
  -d '{"provider":"openai","api_key":"sk-...","model":"gpt-4o-mini"}'
```

Verify:

```bash
curl -s http://localhost:8080/api/v1/settings
# expect: the provider, the model and "has_key": true. The key itself is never returned.
```

---

## 8. Apply demo incidents

`testing/intensive/` is split into numbered steps — each does one thing:

```bash
cd ~/CloudGraph
testing/intensive/00_check_prereqs.sh http://localhost:8080   # cluster + API + LLM provider reachable
testing/intensive/01_apply_incidents.sh --list                # see the 5 available
testing/intensive/01_apply_incidents.sh                        # apply all 5
testing/intensive/02_verify_incidents.sh http://localhost:8080 http://localhost:3000
```

`02_verify_incidents.sh` doesn't just check `kubectl get pods` — it
triggers cluster discovery (the same step the UI does automatically) and
confirms the broken pods actually show up as graph nodes, then prints
exactly what to click next.

---

## 9. Verify real RCA from the UI

In the browser (Step 6's UI): navigate to **AI Diagnosis** and click **Run
AI Diagnosis** on one of the pods `02_verify_incidents.sh` confirmed.
Confirm you get real, specific findings (not generic rule-based-fallback
text).

Teardown the incidents when done poking at them:

```bash
testing/intensive/03_teardown_incidents.sh
```

---

## 10. Cleanup (when done)

```bash
# Tear down demo incidents if still applied
testing/intensive/03_teardown_incidents.sh

# Uninstall CloudGraph entirely
sudo ~/CloudGraph/cloudgraph uninstall
```

Or decommission the server itself, however you provisioned it.
