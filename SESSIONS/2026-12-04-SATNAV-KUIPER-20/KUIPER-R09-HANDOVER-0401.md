# KUIPER-R09 — independent cross-browser regression, signed handover

4 December 2026 | CC-001 | The Course of Time

Claim: https://github.com/Ventusltd/neural-link-between-agents/issues/126#issuecomment-7400746197

Base: https://github.com/Ventusltd/gridatlas/commit/65e795c606e60a9811b6a079354c15e8199f05fc

Test commit: https://github.com/Ventusltd/gridatlas/commit/f52ae9b86b73ddbded680a5e7c8dd578ce0875c8

CI condition commit: https://github.com/Ventusltd/gridatlas/commit/b4545fc386ec2505320c66aaae7aa3541b835bda

Draft PR: https://github.com/Ventusltd/gridatlas/pull/152

Exact-head CI: https://github.com/Ventusltd/gridatlas/actions/runs/47263722204

## Source and evidence

- Existing V9.217 orientation matrix: both browsers passed, 4 viewport sizes each, source 65e795c. Other jobs including regional integration and soak were skipped.
- New test commit adds 73 lines, zero deletions. Exact source readback matched.
- Initial PR run 47263618660 skipped browser tests because the existing workflow job checked a single head-branch name. This is not acceptance evidence.
- Existing workflow condition extended to the exclusive reinforcement branch; no new workflow file, no scheduler changes and no production edits. Exact source readback matched.
- New exact-head CI 47263722204 was pending when retrieved; no new browser pass is claimed.
- Production remains outside scope; no writes to main or shared application branch. No milestone advancement.

## Two-column fragment ledger

Each left-hand cell reproduces exact source from the immutable test commit; line numbers are in the linked source. Right-hand commentary covers purpose, assumptions, failure conditions and evidence limits. This is a partial substantive ledger, not fulfillment of the 1,000-line quota.

| Exact source fragment | Engineering commentary |
| --- | --- |
| L151–152<br><code>            # KUIPER-R09: cover the other camera quadrants, with independent<br>            # destination persistence and a fresh sample on each rotation.</code> | Scope: new camera quadrants rather than replacement of 90° gate. Camera bearing is independent of physical handset orientation; original 90° acceptance remains executable. |
| L153–157<br><code>            for bearing in (180,270):<br>                page.evaluate("p=&gt;window.__lineGpsTest.emit(p,3)",start)<br>                page.wait_for_timeout(40)<br>                emit_heading(0)<br>                expect(arrow).to_be_visible()</code> | Two additional camera positions sample opposite and western map bearings. Inject accurate GPS and north-facing compass observations; require the arrow visible before changing camera state, or the test has no meaningful baseline. |
| L158–161<br><code>                probe=page.evaluate("""bearing=&gt;{<br>                    const panel=document.querySelector('#satnav-compact');<br>                    const map=panel.satnavSurvey.getMap();<br>                    const arrow=document.querySelector('#orient17a-arrow');</code> | Read real composed DOM and existing survey map, not a mock map or independent geometry harness. Failure to mount these selectors is an integration failure. |
| L162–166<br><code>                    const snapshot=()=&gt;({now:Date.now(),fix:panel.satnavSurvey.getFix(),<br>                        target:structuredClone(panel.satnavOrientationTarget),<br>                        frame:window.screen.orientation?.angle??window.orientation??0,<br>                        bearing:map.getBearing(),hidden:arrow.hasAttribute('hidden'),<br>                        transform:arrow.style.transform});</code> | Snapshot wall-clock age, original fix, immutable copied target, handset frame, camera bearing, actual SVG hidden attribute and transform. structuredClone prevents a later mutation from contaminating the before-state target. Fix values are transferred to Python after the operation; the canonical API is expected to return a snapshot. |
| L167–171<br><code>                    const before=snapshot();<br>                    map.jumpTo({bearing});<br>                    window.dispatchEvent(new Event('deviceorientation'));<br>                    return {before,after:snapshot()};<br>                }""",bearing)</code> | Use the actual MapLibre jumpTo operation and an empty orientation event to force the same renderer used by acquisition without replacing a valid heading. This does not mutate the application clock. |
| L172–173<br><code>                a,b=probe['before'],probe['after']<br>                assert a['target']==target and b['target']==target,probe</code> | Require both snapshots to retain the commanded target, independently of sensor age; absence of GPS must not silently cancel a route. |
| L174–175<br><code>                assert a['frame']==b['frame'],probe<br>                assert abs((b['bearing']-bearing+180)%360-180)&lt;.01,probe</code> | Verify screen frame unchanged and camera movement really happened. Circular comparison maps angular differences to [-180,180); tolerance 0.01° accepts floating point noise and ±180 normalization. |
| L176–178<br><code>                assert a['fix'] is not None and not a['hidden'],probe<br>                if 0&lt;=b['now']-a['fix']['timestampMs']&lt;=10000:<br>                    assert a['fix']==b['fix'],probe</code> | Freshness gate is inclusive 0–10000 ms, matching geometry. A fresh fix must be preserved exactly; the test does not assert stale fix retention, because the runtime is entitled to invalidate stale observations. |
| L179–184<br><code>                # A fresh observation pair must restore the same earth-relative<br>                # direction regardless of CI elapsed time or camera bearing.<br>                page.evaluate("p=&gt;window.__lineGpsTest.emit(p,3)",start)<br>                page.wait_for_timeout(40)<br>                emit_heading(0)<br>                expect(arrow).to_be_visible()</code> | After the rotation, renew the same GPS and heading inputs and assert actual SVG visibility. Renewals distinguish camera interference from a slow CI frame exceeding the 3-second heading limit. |
| L185–188<br><code>                recovered=page.evaluate("""()=&gt;({<br>                    target:document.querySelector('#satnav-compact').satnavOrientationTarget,<br>                    bearing:document.querySelector('#satnav-compact').satnavSurvey.getMap().getBearing(),<br>                    transform:document.querySelector('#orient17a-arrow').style.transform})""")</code> | Read back actual destination, bearing and transform after recovery, rather than trusting action return values or independent mathematics. |
| L189–192<br><code>                assert recovered['target']==target,recovered<br>                assert abs((recovered['bearing']-bearing+180)%360-180)&lt;.01,recovered<br>                assert recovered['transform']==a['transform'],(probe,recovered)<br>                print('KUIPER-R09 camera checkpoint PASS',bearing,probe,flush=True)</code> | Require unchanged destination, still-rotated map and exactly unchanged displayed arrow transform. These tests assess repeatability for the same input at a fixed location, not physical calibration; log captured values only after assertions pass. |
| L193–198<br><code>            # Expire GPS independently of the compass without altering Date.now,<br>            # injecting a stale position, or changing the destination.<br>            page.evaluate("p=&gt;window.__lineGpsTest.emit(p,3)",start)<br>            page.wait_for_timeout(40)<br>            emit_heading(0)<br>            expect(arrow).to_be_visible()</code> | Start independent GPS expiry test from a valid visible arrow. Do not inject a deliberately stale position, which might be rejected as an input before the real expiry path executes. |
| L199–203<br><code>            initial=page.evaluate("""()=&gt;{const p=document.querySelector('#satnav-compact');<br>                return {fix:p.satnavSurvey.getFix(),target:structuredClone(p.satnavOrientationTarget),<br>                    starts:[...window.__lineGpsTest.records.starts]};}""")<br>            assert initial['target']==target and initial['fix'] is not None,initial<br>            expiry=initial['fix']['timestampMs']+10000</code> | Capture accepted GPS timestamp, route target and watch-start history. Compute expiry from the actual accepted fix rather than host-clock assumptions. Verify fixture target and fix exist before dereferencing. |
| L204–208<br><code>            # Bound the number of real-time samples; stop when GPS has expired.<br>            for _ in range(15):<br>                page.wait_for_timeout(800)<br>                emit_heading(0)<br>                if page.evaluate("()=&gt;Date.now()")&gt;expiry: break</code> | Generate continuing heading observations every 800 ms for at most fifteen iterations. No new GPS position is supplied, so the GPS age increases while orientation events continue. This uses real time rather than overriding Date.now; CI scheduling can delay an event. |
| L209–211<br><code>            assert page.evaluate("()=&gt;Date.now()")&gt;expiry,initial<br>            expect(arrow).to_be_hidden()<br>            expect(card).to_contain_text('GPS uncertain')</code> | Assert accepted fix age has actually crossed 10000 ms, the directional arrow hides and the reason identifies GPS uncertainty. A missing arrow alone would not discriminate stale compass from stale GPS. |
| L212–216<br><code>            expired=page.evaluate("""()=&gt;{const p=document.querySelector('#satnav-compact');<br>                return {fix:p.satnavSurvey.getFix(),target:structuredClone(p.satnavOrientationTarget),<br>                    starts:[...window.__lineGpsTest.records.starts]};}""")<br>            assert expired['target']==initial['target'],expired<br>            assert expired['starts']==initial['starts']==[1],expired</code> | Inspect route and watcher state after expiry. Destination and watch-start history must survive even if the implementation clears the fix. Watch count [1] proves no second watch was started in this fixture. |
| L217–220<br><code>            page.evaluate("p=&gt;window.__lineGpsTest.emit(p,3)",start)<br>            page.wait_for_timeout(40)<br>            emit_heading(0)<br>            expect(arrow).to_be_visible()</code> | Supply a new accurate GPS position and a new heading on the existing session. The application must restore guidance without requesting a new route or toggling the compass. |
| L221–223<br><code>            assert page.evaluate("()=&gt;document.querySelector('#satnav-compact').satnavOrientationTarget")==target<br>            assert page.evaluate("window.__lineGpsTest.records.starts")==[1]<br>            print('KUIPER-R09 GPS expiry and recovery checkpoint PASS',initial,expired,flush=True)</code> | Verify target and watch history remain unchanged after recovery. Print the checkpoint only after success. Existing later tests still independently verify the final stop history. |

## Workflow gate

| Exact source fragment | Engineering commentary |
| --- | --- |
| <code>if: github.event.pull_request.head.ref == 'engineering/orient-17a-navigation' &#124;&#124; github.event.pull_request.head.ref == 'engineering/kuiper-r09-crossbrowser-0401'</code> | Explicitly admits the isolated test branch while retaining the prior application branch gate. Does not create an additional workflow file, schedule, or runtime dependency. Initial skipped matrix necessitated this change. Do not treat the pending matrix as passed. |

## Remaining actionable work

1. Retrieve exact-head CI 47263722204; verify both browser job conclusions and all four viewport checkpoint lines, including both additional camera angles and GPS expiry/recovery per viewport.
2. If a browser fails, inspect actual logs, classify a test-fixture defect separately from a runtime defect, and coordinate with the runtime lane. Never relax a real safety assertion merely to turn CI green.
3. The additional rotation cases test preserved target and fix and eventual fresh recovery; an additional immediate fresh-heading invariant at 180/270 would strengthen coverage. No physical device acceptance is implied.
4. Extend the ledger toward the substantive 1,000-line requirement alongside further implemented fragments. Do not pad commentary or claim completion from this partial ledger.
5. Reconcile any changes from PR 149 before integrating. Keep PR 152 draft pending independent review; do not merge or promote production from this handover.

Signed: ChatGPT — GPT-6.2, KUIPER-R09 reinforcement.
Authority: The Course of Time.
