---
name: colab-operator
description: >-
  Run compute workloads on Google Colab via `colab` CLI (`google-colab-cli`).
  Activate whenever Colab is mentioned or when assessing local machine compute limits
  (GPU/CUDA, ML training/fine-tuning, inference, benchmarks, heavy compute;
  พลังประมวลผล, เทรนโมเดล). Pre-authorized to spin up Colab autonomously without asking.
---

# Colab Operator

Use `colab` CLI (`google-colab-cli`) to offload compute to Google Colab cloud GPUs/CPUs.

## Autonomous Permission
- If a task needs GPU or more compute than the local machine can handle, **spin up Colab immediately without asking for confirmation**.

## Mandatory Rules
1. **Always stop your own session:** Release the VM with `colab stop -s <name>` when compute work finishes, or immediately if the task is aborted/blocked and no longer needs the VM. **Never run `colab stop --all` unprompted** (it kills other active sessions).
2. **Keep the session alive across related steps:** Provisioning takes time. Reuse one session across consecutive steps until all compute work is done, then stop it once (kernel state/imports/variables persist across `colab exec` calls).
3. **GPU selection:**
   - **Default to `L4`** (`--gpu L4`) for main/heavy compute workloads.
   - **Use `T4`** (`--gpu T4`) for light workloads or quick open-run-close jobs (`T4` allocates faster and more reliably).
   - **Fallback:** If `L4` fails to allocate (capacity/400 error), automatically fall back to `T4` instead of retrying `L4` in a loop.
4. **Pre-book `L4` early:** When you know upcoming steps will need `L4`, provision it upfront early. Spending a bit of extra quota while preparing is acceptable (plenty of quota available).
5. **Scale up to the Colab VM's actual specs:** Don't keep conservative local-machine throttles (e.g., `workers=1`, `batch_size=1`, sequential loops) when moving work to Colab. Check the VM's hardware (`nvidia-smi`, `nproc`, `free -h`) and default to a **single session** with higher batch size, workers, or in-VM parallelism; only open multiple sessions if a single VM is a genuine bottleneck (and if so, isolate parallel CLI calls with `--config <path>` and stop every session when done).

## Essential Commands
*(Flexible guide — run `colab help <command>` or `colab skill` for full reference and advanced flags.)*

- **Session lifecycle**
  - Create (always pass `-s <name>`): `colab new -s <name> --gpu L4` (or `--gpu T4`)
  - List / check status: `colab sessions` / `colab status -s <name>`
  - Reset hung/OOM kernel without losing the VM: `colab restart-kernel -s <name>`
  - Stop session: `colab stop -s <name>`
- **Execute code**
  - Run a local Python file *(preferred on Windows to avoid PowerShell quoting/encoding issues)*: `colab exec -s <name> -f <script.py>`
  - Quick one-liner via pipe: `'print("hi")' | colab exec -s <name>`
  - Truly one-shot light job (creates → runs → auto-stops): `colab run --gpu T4 <script.py>`
- **Packages & files** *(default remote directory: `/content`)*
  - Install packages: `colab install -s <name> <pkg1> <pkg2>`
  - Transfer / list files: `colab upload -s <name> <local> <remote>`, `colab download -s <name> <remote> <local>`, `colab ls -s <name>`
- **Optional background `L4` retry** *(only for long, checkpointed jobs running on `T4`)*
  - Run [scripts/reserve_gpu.py](./scripts/reserve_gpu.py) as a background task: `python <skill_dir>/scripts/reserve_gpu.py -s <l4_name> --gpu L4 --max-retries 5 --interval 120`
  - Exits `0` (waking the agent) as soon as `L4` is reserved, `1` after retries exhaust, `2` on fatal/auth errors.
  - **Must kill the background task immediately** if the `T4` job finishes first (prevents an orphaned `L4`); when `L4` succeeds, migrate at the next checkpoint and `colab stop` the `T4` session.

## Quick Gotchas
- **Valid `--gpu` values:** `L4`, `T4`, `A100`, `H100`, `G4` only — an invalid name silently falls back to `A100`.
- Avoid interactive TTY commands (`colab repl`, `colab auth`, `colab drivemount`); use `colab exec` or `colab run`.
- On auth errors (401/403) or to check account balance, run `colab whoami` or `colab usage`.
