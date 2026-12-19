"""Fable Realm - Coloring Book 10S."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/application/coloring_generation_queue.py': [('    if op == "queue_resume":',
                                                               '    if op == "queue_set_budget":\n'
                                                               '        if queue["method"] == "local" or '
                                                               'queue["status"] != "paused":\n'
                                                               '            raise ValueError("Pause the paid '
                                                               'queue before changing its budget.")\n'
                                                               '        budget = '
                                                               'money(action.get("budget"))\n'
                                                               '        if budget <= 0 or budget < '
                                                               'money(queue["estimate"]) * '
                                                               'queue["attempts"]:\n'
                                                               '            raise ValueError("Budget must '
                                                               'cover estimated requests already '
                                                               'attempted.")\n'
                                                               '        queue["budget"] = str(budget)\n'
                                                               '    elif op == "queue_retry_failed":\n'
                                                               '        if queue["status"] != "paused" or '
                                                               'any(job["status"] in ("running", '
                                                               '"uncertain") for job in queue["jobs"]):\n'
                                                               '            raise ValueError("Pause the '
                                                               'queue and resolve interrupted requests '
                                                               'first.")\n'
                                                               '        failed = [job for job in '
                                                               'queue["jobs"] if job["status"] == "failed"]\n'
                                                               '        if not failed:\n'
                                                               '            raise ValueError("There are no '
                                                               'failed requests to retry.")\n'
                                                               '        if queue["method"] != "local" and '
                                                               'money(queue["estimate"]) * '
                                                               '(queue["attempts"] + len(failed)) > '
                                                               'money(queue["budget"]):\n'
                                                               '            raise ValueError("Increase the '
                                                               'estimated budget before retrying.")\n'
                                                               '        for job in failed:\n'
                                                               '            job["status"] = "queued"\n'
                                                               '            job.pop("error", None)\n'
                                                               '    elif op == "queue_resume":'),
                                                              ('        if any(job["status"] in ("running", '
                                                               '"uncertain") for job in queue["jobs"]):\n'
                                                               '            raise ValueError("Resolve the '
                                                               'interrupted request before resuming.")',
                                                               '        if any(job["status"] in ("running", '
                                                               '"uncertain", "failed") for job in '
                                                               'queue["jobs"]):\n'
                                                               '            raise ValueError("Resolve or '
                                                               'retry the interrupted request before '
                                                               'resuming.")'),
                                                              ('                job["error"] = "The page was '
                                                               'removed while generation was running."',
                                                               '                job["error"] = "The page was '
                                                               'removed while generation was running."\n'
                                                               '                queue["status"] = "paused"')],
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': [('</style>',
                                                                    '.rr-coloring-panel progress '
                                                                    '{width:100%;height:8px;accent-color:#70d989;}\n'
                                                                    '.rr-queue-stats '
                                                                    '{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:8px '
                                                                    '0;}\n'
                                                                    '.rr-queue-stats div '
                                                                    '{display:grid;gap:3px;padding:5px;border:1px '
                                                                    'solid #495568;text-align:center;}\n'
                                                                    '.rr-queue-stats strong '
                                                                    '{color:#70d989;font-size:17px;}\n'
                                                                    '.rr-queue-stats small '
                                                                    '{font-size:10px;overflow-wrap:anywhere;}\n'
                                                                    '</style>')],
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': [('            total.textContent = pages.length + '
                                                             "' pages · estimated $' + totalCost.toFixed(4);",
                                                             '            total.textContent = queueMethod '
                                                             "=== 'local' ? pages.length + ' pages · Local "
                                                             "processing' : pages.length + ' pages · "
                                                             "estimated $' + totalCost.toFixed(4);"),
                                                            ('    const done = queue.jobs.filter(job => '
                                                             "job.status === 'done').length;\n"
                                                             '    const waiting = queue.jobs.filter(job => '
                                                             "job.status === 'queued').length;\n"
                                                             "    panel.append(node('p', "
                                                             "queue.status.toUpperCase() + ' · ' + done + ' "
                                                             "/ ' + queue.jobs.length + ' saved · ' + "
                                                             "waiting + ' waiting'));\n"
                                                             "    panel.append(node('p', 'Estimated "
                                                             "commitments: $' + (Number(queue.estimate) * "
                                                             'queue.attempts).toFixed(4) +\n'
                                                             "        ' / $' + "
                                                             "Number(queue.budget).toFixed(4) + '. Actual AI "
                                                             "charges may differ.'));",
                                                             '    const done = queue.jobs.filter(job => '
                                                             "job.status === 'done').length;\n"
                                                             '    const waiting = queue.jobs.filter(job => '
                                                             "job.status === 'queued').length;\n"
                                                             '    const failed = queue.jobs.filter(job => '
                                                             "['failed','uncertain'].includes(job.status)).length;\n"
                                                             "    panel.append(node('p', "
                                                             "queue.status.toUpperCase() + ' · ' + done + ' "
                                                             "/ ' + queue.jobs.length + ' saved · ' + "
                                                             "waiting + ' waiting'));\n"
                                                             "    const progress = node('progress'); "
                                                             'progress.max = queue.jobs.length || 1; '
                                                             'progress.value = done;\n'
                                                             "    progress.setAttribute('aria-label', 'Queue "
                                                             "progress'); panel.append(progress);\n"
                                                             "    const stats = node('div', '', "
                                                             "'rr-queue-stats');\n"
                                                             '    for (const [label,value] of '
                                                             "[['COMPLETED',done],['WAITING',waiting],['NEEDS "
                                                             "ATTENTION',failed]]) {\n"
                                                             "        const item=node('div'); "
                                                             "item.append(node('strong',String(value)),node('small',label)); "
                                                             'stats.append(item);\n'
                                                             '    }\n'
                                                             '    panel.append(stats);\n'
                                                             "    const methods={local:'Local "
                                                             "conversion',redraw:'AI Redraw',generate:'AI "
                                                             "Generate'};\n"
                                                             "    panel.append(node('p', 'METHOD · ' + "
                                                             '(methods[queue.method] || queue.method)));\n'
                                                             "    if (queue.method === 'local') {\n"
                                                             "        panel.append(node('p', 'COST · Local "
                                                             "processing'));\n"
                                                             '    } else {\n'
                                                             '        const '
                                                             'committed=Number(queue.estimate)*queue.attempts;\n'
                                                             '        const '
                                                             'remaining=Number(queue.estimate)*waiting;\n'
                                                             "        panel.append(node('p', 'Estimated "
                                                             "attempted $' + committed.toFixed(4) + ' · "
                                                             "remaining $' + remaining.toFixed(4) + ' · "
                                                             "budget $' + "
                                                             'Number(queue.budget).toFixed(4)));\n'
                                                             "        panel.append(node('p', 'Estimates are "
                                                             'user supplied. Actual provider charges may '
                                                             "differ.'));\n"
                                                             "        if (queue.status === 'paused') {\n"
                                                             '            const '
                                                             "label=node('label','Estimated budget · USD'); "
                                                             "const input=node('input');\n"
                                                             "            input.type='number'; "
                                                             "input.min='0.0001'; input.max='10000'; "
                                                             "input.step='0.0001'; "
                                                             'input.value=queue.budget;\n'
                                                             '            '
                                                             "input.setAttribute('aria-label','Update "
                                                             "estimated budget USD'); label.append(input);\n"
                                                             '            '
                                                             "panel.append(label,actionButton('Update "
                                                             "budget','queue-budget',control=>request('queue_set_budget',{book:book.id,queue:queue.id,budget:input.value},control)));\n"
                                                             '        }\n'
                                                             '    }'),
                                                            ("        actions.append(actionButton('Resume "
                                                             "queue', 'queue-resume', control => {\n"
                                                             '            setQueueOwner(queue.id);',
                                                             "        actions.append(actionButton('Resume "
                                                             "queue', 'queue-resume', control => {\n"
                                                             "            if (queue.method !== 'local') {\n"
                                                             '                const estimated = '
                                                             '(Number(queue.estimate) * '
                                                             'waiting).toFixed(4);\n'
                                                             "                if (!host.confirm('Resume ' + "
                                                             "waiting + ' paid AI request(s)? Estimated "
                                                             "remaining cost: $' + estimated + '. Provider "
                                                             "charges may differ.')) return;\n"
                                                             '            }\n'
                                                             '            setQueueOwner(queue.id);'),
                                                            ('    panel.append(actions);\n'
                                                             '    if (problem && !queueInFlight) {',
                                                             "    if (queue.status === 'paused' && "
                                                             'queue.jobs.some(job => job.status === '
                                                             "'failed') && !problem) {\n"
                                                             "        actions.append(actionButton('Retry "
                                                             "failed', 'queue-retry-failed', control =>\n"
                                                             "            request('queue_retry_failed', "
                                                             '{book:book.id, queue:queue.id}, control)));\n'
                                                             '    }\n'
                                                             '    panel.append(actions);\n'
                                                             '    if (problem && !queueInFlight) {'),
                                                            ("        footer.append(node('p', "
                                                             'pages.filter(item => '
                                                             "item.active_outline).length + ' / ' + "
                                                             "pages.length + ' outlines ready'));",
                                                             "        footer.append(node('p', "
                                                             'pages.filter(item => '
                                                             "item.active_outline).length + ' / ' + "
                                                             "pages.length + ' outlines ready'));\n"
                                                             '        const queue=book.generation_queue;\n'
                                                             '        if (queue && '
                                                             "['paused','running'].includes(queue.status)) "
                                                             '{\n'
                                                             '            const '
                                                             "done=queue.jobs.filter(job=>job.status==='done').length;\n"
                                                             "            const button=node('button','QUEUE "
                                                             "' + queue.status.toUpperCase() + ' · ' + done "
                                                             "+ '/' + queue.jobs.length);\n"
                                                             "            button.type='button'; "
                                                             "button.addEventListener('click',()=>{designerTab='queue';renderPanel();}); "
                                                             'footer.append(button);\n'
                                                             '        }')]}
new_files = {}

def replace_file(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

def main():
    pending = {}
    for name, edits in changes.items():
        path = root / name
        if not path.is_file():
            raise SystemExit(f"Brak {path}. Umiesc patch w katalogu glownym fable-realm.")
        old = data = path.read_bytes()
        eol = b"\r\n" if b"\r\n" in data else b"\n"
        for before, after in edits:
            a,b = [s.encode().replace(b"\n", eol) for s in (before,after)]
            if data.count(b) == 1 and a not in data.replace(b, bytes(), 1):
                continue
            if data.count(a)!=1 or b in data:
                raise SystemExit(f"Inna wersja {name}. Przerwano bez zmian.")
            data=data.replace(a,b,1)
        if data != old:
            pending[path]=(old,data)
    for name, content in new_files.items():
        path = root / name
        data = content.encode()
        if path.exists():
            if path.read_bytes() != data:
                raise SystemExit(f"Plik {path} juz istnieje i ma inna tresc. Przerwano bez zmian.")
        else:
            pending[path] = (None, data)
    if not pending:
        print("Patch jest juz wdrozony.")
        return
    backup=root / datetime.now().strftime("reading_room_10s_backup_%Y%m%d_%H%M%S_%f")
    for path in pending:
        dest=backup/path.relative_to(root)
        dest.parent.mkdir(parents=True,exist_ok=True)
        if path.is_file():
            shutil.copy2(path,dest)
    done=[]
    try:
        for path,(old,data) in pending.items():
            existing = path.read_bytes() if path.exists() else None
            if existing != old:
                raise RuntimeError(f"Plik zmienil sie podczas instalacji: {path}")
            path.parent.mkdir(parents=True, exist_ok=True)
            replace_file(path,data)
            done.append(path)
    except BaseException:
        for path in reversed(done):
            original = pending[path][0]
            if original is None:
                path.unlink(missing_ok=True)
            else:
                replace_file(path, original)
        raise
    print("OK - Coloring Book 10S. Kopia:",backup)

if __name__=="__main__":
    main()

