# Harsh Kumar’s GitHub profile

The root `README.md` and committed SVG files are ready to display. No web server, external image service, package installation or personal token is required.

## Setup and publishing

The profile appears on [HarshK2903](https://github.com/HarshK2903) while this repository is public and the root README is present on the default branch. See [GitHub’s profile README guide](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme).

Clone the profile repository into a new directory to work on it.

```bash
git clone https://github.com/HarshK2903/HarshK2903.git
cd HarshK2903
git switch -c profile-update
```

After editing and running the checks below, review the diff and stage only the intended content. Push the branch and open a pull request against the default branch. Inspect the rendered README in both GitHub appearances before merging.

```bash
git diff --stat
git add -- README.md config/profile.json assets
git diff --cached --stat
git commit -m "Update profile content and artwork"
git push -u origin profile-update
```

To verify automation, open **Actions → Refresh profile activity → Run workflow** on the default branch. The built-in token needs **contents: write** to save generated assets. If the branch requires reviews for bot commits, use the manual refresh below from a reviewed branch.

## Update content or artwork


Use Python 3.10 or later. All repository scripts use the standard library. Edit `config/profile.json` and then run the commands below from the repository root.

```bash
python3 -B scripts/build.py
python3 -B scripts/check.py
python3 -B scripts/test_activity.py
```

- Fill in `education`, `location`, `goal` or `contact` only when you want those details public. Empty values are omitted. Enter a plain public email address and full HTTPS URLs for other links. The GitHub contact is automatic.
- Edit `focus` for recent work. Each entry holds a title, a repository and file path on main, and a sentence. Update both taglines and keep each typing phrase within 41 characters.
- Each project has two desktop lines and two shorter compact lines, two stack labels and an illustration key. Check line lengths visually on both layouts after editing. Omit `demo` if there is no working public demo.
- To retire a project or badge, remove its corresponding generated SVG pair after reviewing the paths. The checker reports unused images. Keep the paths and credits for new icons up to date.
- `scripts/design.py` defines colors and shared SVG elements. `scripts/artwork.py` draws the HK mark, animated lines, typing effect, project illustrations, badges and footer. Responsive SVG styles switch at a rendered width of 550 px. Motion-sensitive elements have separate still sources as well as internal reduced-motion rules.
- Edit the configuration or generators instead of hand-editing generated files. Keep the configuration, regenerated README and artwork in the same commit.

## Refresh the dashboard and snake

The single [workflow](.github/workflows/activity.yml) updates both graphics at 02:23 UTC daily (07:53 IST) or by manual dispatch. One [GraphQL query](https://docs.github.com/en/graphql/reference/users) retrieves public repositories owned by HarshK2903 and dated contribution levels. Running without a token locally uses GitHub’s public REST profile and signed-out calendar page. The HTML parser depends on GitHub’s calendar markup. Incomplete or stale responses cause the refresh to fail before replacing the snapshot.

```bash
python3 -B scripts/activity.py
python3 -B scripts/check.py
```

Use `python3 -B scripts/activity.py --offline` to redraw the saved data. The main build also works offline.

- The repository count includes public forks. An active day has a nonzero GitHub contribution level. The bars count active dates by weekday, Monday through Sunday, over the latest 365 calendar days. The chart deliberately avoids summing contribution events.
- The snake follows the real active squares from left to right. Each column starts on Sunday. It travels through inactive squares to reach the next active date. Reduced motion leaves the calendar visible.
- `assets/stats/calendar.json` stores only the account, public count, end date and 365 levels from oldest to newest. Both themes share one snapshot. The window moves each day even when there are no new contributions. Rerunning with unchanged data makes no commit.
- The workflow runs only in the named profile repository on its default branch. It has no push trigger. GitHub may delay runs or disable schedules in an inactive public repository. See [scheduled workflow behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
- If an API or validation step fails, the previously committed assets remain available. Check the log before retrying. After a concurrent change, rerun on the latest default branch. No force push is needed.
