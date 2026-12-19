"""Fable Realm - Coloring Book 10A and 10B."""
from pathlib import Path
from datetime import datetime
import os
import shutil
import tempfile

root = Path(__file__).resolve().parent
changes = {'src/fable_realm/ui/assets/interface/final_story.html': [('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]) .st-key-rr_path { '
                                                           'visibility: visible; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]) .st-key-rr_path { '
                                                           'visibility: visible; }'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main { '
                                                           'visibility: hidden; }',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main { '
                                                           'visibility: hidden; }'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-rr_path {'),
                                                          ('.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main {',
                                                           '.st-key-rr_frame:is([data-rr-view="navigator"], '
                                                           '[data-rr-view="cover"], '
                                                           '[data-rr-view="publish"], '
                                                           '[data-rr-view="pages"]):has(.bios-toggle[aria-expanded="true"]) '
                                                           '.st-key-fable-coauthor-workspace-reading-main '
                                                           '{')],
 'src/fable_realm/ui/assets/interface/reading_path.html': [("    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            "cover], ['publish', publish]]) {",
                                                            '    const coloringTab = '
                                                            'frame.querySelector(\'[data-tars-target="reading-coloring"], '
                                                            '[data-rr-tab="pages"]\');\n'
                                                            "    for (const [tab, button] of [['home', "
                                                            "home], ['navigator', navigator], ['cover', "
                                                            "cover], ['publish', publish], ['pages', "
                                                            'coloringTab]]) {'),
                                                           ('    const book = '
                                                            "Boolean(frame.querySelector('.rr-book-structure'));\n"
                                                            '    if (!book && cover) return;\n'
                                                            '    if (frame.rrBookMode !== book) {\n'
                                                            '        frame.rrBookMode = book;\n'
                                                            '        if (!book || frame.dataset.rrView !== '
                                                            "'cover') frame.dataset.rrView = book ? "
                                                            "'navigator' : 'home';\n"
                                                            '    }',
                                                            '    const book = '
                                                            "Boolean(frame.querySelector('.rr-book-structure'));\n"
                                                            '    const coloring = '
                                                            "Boolean(frame.querySelector('.rr-coloring-panel'));\n"
                                                            '    if (!book && !coloring && (cover || '
                                                            'coloringTab)) return;\n'
                                                            "    const mode = coloring ? 'coloring' : (book "
                                                            "? 'book' : 'reading');\n"
                                                            '    if (frame.rrReadingMode !== mode) {\n'
                                                            '        frame.rrReadingMode = mode;\n'
                                                            '        frame.dataset.rrView = coloring ? '
                                                            "'pages' : (book ? 'navigator' : 'home');\n"
                                                            '    }')],
 'src/fable_realm/ui/book_preview.py': [('def _book_image(image):',
                                         'def _book_image(image, max_size=(3600, 3600)):'),
                                        ('        preview.thumbnail((3600, 3600))',
                                         '        preview.thumbnail(max_size)')],
 'src/fable_realm/ui/final_story_page.py': [('from .book_preview import render_book_preview',
                                             'from .book_preview import render_book_preview\n'
                                             'from .coloring_book_page import render_coloring_book'),
                                            ('def _terminal(scenes, index, visit, navigator, book=False):',
                                             'def _terminal(scenes, index, visit, navigator, book=False, '
                                             'coloring=False):'),
                                            ('    feedback = st.session_state.pop("rr_feedback", "")',
                                             '    if coloring:\n'
                                             '        tabs = [("PAGES", "reading-coloring")]\n'
                                             '        message_id = "coloring-book"\n'
                                             '        message = "COLORING BOOK\\n\\nOpen PAGES to create a '
                                             'coloring book and arrange its pages."\n'
                                             '    feedback = st.session_state.pop("rr_feedback", "")'),
                                            ('    if command:\n        if book:',
                                             '    if command:\n'
                                             '        if coloring:\n'
                                             '            st.session_state["rr_feedback"] = "Open PAGES to '
                                             'manage your coloring book."\n'
                                             '        elif book:'),
                                            ('def render_final_story(services, user_id):',
                                             'def _select_reading_mode(mode, scope):\n'
                                             '    st.session_state.pop("rr_book_scope", None)\n'
                                             '    st.session_state.pop("rr_coloring_scope", None)\n'
                                             '    if mode == "book":\n'
                                             '        st.session_state["rr_book_scope"] = scope\n'
                                             '    elif mode == "coloring":\n'
                                             '        st.session_state["rr_coloring_scope"] = scope\n'
                                             '\n'
                                             '\n'
                                             'def render_final_story(services, user_id):'),
                                            ('        show_book = st.session_state.get("rr_book_scope") == '
                                             'book_scope\n'
                                             '        with modes:\n'
                                             '            mode_label = "BOOK PREVIEW" if show_book else '
                                             '"READING MODE"',
                                             '        show_book = st.session_state.get("rr_book_scope") == '
                                             'book_scope\n'
                                             '        show_coloring = not show_book and '
                                             'st.session_state.get("rr_coloring_scope") == book_scope\n'
                                             '        with modes:\n'
                                             '            mode_label = "READING MODE"\n'
                                             '            if show_book:\n'
                                             '                mode_label = "BOOK PREVIEW"\n'
                                             '            elif show_coloring:\n'
                                             '                mode_label = "COLORING BOOK"'),
                                            ('                    "Reading Mode", key="rr_mode_reading", '
                                             'disabled=not show_book,\n'
                                             '                    on_click=st.session_state.pop, '
                                             'args=("rr_book_scope", None), use_container_width=True,',
                                             '                    "Reading Mode", key="rr_mode_reading", '
                                             'disabled=not (show_book or show_coloring),\n'
                                             '                    on_click=_select_reading_mode, '
                                             'args=("read", book_scope), use_container_width=True,'),
                                            ('                    on_click=st.session_state.update, '
                                             'kwargs={"rr_book_scope": book_scope}, '
                                             'use_container_width=True,\n'
                                             '                )\n'
                                             '                for mode in ("Immersive Mode", "Coloring Book '
                                             'Preview"):\n'
                                             '                    st.button(mode, disabled=True, '
                                             'use_container_width=True)',
                                             '                    on_click=_select_reading_mode, '
                                             'args=("book", book_scope), use_container_width=True,\n'
                                             '                )\n'
                                             '                st.button(\n'
                                             '                    "Coloring Book", key="rr_mode_coloring", '
                                             'disabled=show_coloring,\n'
                                             '                    on_click=_select_reading_mode, '
                                             'args=("coloring", book_scope), use_container_width=True,\n'
                                             '                )\n'
                                             '                st.button("Immersive Mode", disabled=True, '
                                             'use_container_width=True)'),
                                            ('    if show_book:\n        preference_key',
                                             '    if show_coloring:\n'
                                             '        scope = '
                                             'sha256(repr(book_scope).encode("utf-8")).hexdigest()\n'
                                             '        collection = render_coloring_book(\n'
                                             '            title, scenes, lambda item: _scene_image(studio, '
                                             'story, item), project.id, user_id, scope,\n'
                                             '        )\n'
                                             '        _terminal(scenes, index, None, collection, '
                                             'coloring=True)\n'
                                             '        components.html(read_ui_asset("reading_path.html"), '
                                             'height=0, width=0)\n'
                                             '        return\n'
                                             '    if show_book:\n'
                                             '        preference_key')]}

new_files = {'src/fable_realm/application/coloring_book_state.py': '"""Manage printable coloring book drafts '
                                                       'independently of the source story."""\n'
                                                       'from copy import deepcopy\n'
                                                       'from uuid import uuid4\n'
                                                       '\n'
                                                       'DIFFICULTIES = ("Little Artists", "Kids", "Junior", '
                                                       '"Standard", "Advanced", "Expert")\n'
                                                       'KINDS = ("story", "collection", "custom")\n'
                                                       '\n'
                                                       '\n'
                                                       'def new_coloring_state():\n'
                                                       '    return {"books": [], "active": None}\n'
                                                       '\n'
                                                       '\n'
                                                       'def _page(scene_id=None, source_title="Blank '
                                                       'page"):\n'
                                                       '    return {\n'
                                                       '        "id": uuid4().hex,\n'
                                                       '        "source": {"kind": "scene" if scene_id is '
                                                       'not None else "blank", "id": scene_id},\n'
                                                       '        "title": source_title, "included": True, '
                                                       '"difficulty": "",\n'
                                                       '        "outline_variants": [], "active_outline": '
                                                       'None, "color_layer": None,\n'
                                                       '        "layout": {},\n'
                                                       '    }\n'
                                                       '\n'
                                                       '\n'
                                                       'def apply_coloring_action(state, action, '
                                                       'scene_titles):\n'
                                                       '    """Apply one validated edit to a copy, keeping '
                                                       'the previous draft intact on error."""\n'
                                                       '    updated = deepcopy(state)\n'
                                                       '    books = updated["books"]\n'
                                                       '    operation = action.get("op")\n'
                                                       '    if operation == "create":\n'
                                                       '        title = action.get("title")\n'
                                                       '        kind = action.get("kind")\n'
                                                       '        difficulty = action.get("difficulty")\n'
                                                       '        if not isinstance(title, str) or not '
                                                       'title.strip() or len(title) > 100:\n'
                                                       '            raise ValueError("Enter a title of 1–100 '
                                                       'characters.")\n'
                                                       '        if kind not in KINDS or difficulty not in '
                                                       'DIFFICULTIES:\n'
                                                       '            raise ValueError("Choose a project type '
                                                       'and difficulty.")\n'
                                                       '        if len(books) >= 40:\n'
                                                       '            raise ValueError("This story already has '
                                                       '40 coloring books.")\n'
                                                       '        pages = []\n'
                                                       '        if kind == "custom":\n'
                                                       '            pages.append(_page())\n'
                                                       '        elif kind == "story":\n'
                                                       '            if len(scene_titles) > 600:\n'
                                                       '                raise ValueError("Choose Collection '
                                                       'to select up to 600 scenes.")\n'
                                                       '            for scene_id, scene_title in '
                                                       'scene_titles.items():\n'
                                                       '                pages.append(_page(scene_id, '
                                                       'scene_title))\n'
                                                       '        book = {\n'
                                                       '            "id": uuid4().hex, "title": '
                                                       'title.strip(), "kind": kind, "difficulty": '
                                                       'difficulty,\n'
                                                       '            "pages": pages, "selected": '
                                                       'pages[0]["id"] if pages else None, "publication": '
                                                       '{},\n'
                                                       '        }\n'
                                                       '        books.append(book)\n'
                                                       '        updated["active"] = book["id"]\n'
                                                       '        return updated\n'
                                                       '\n'
                                                       '    if operation == "open":\n'
                                                       '        if any(book["id"] == action.get("book") for '
                                                       'book in books):\n'
                                                       '            updated["active"] = action["book"]\n'
                                                       '            return updated\n'
                                                       '        raise ValueError("This coloring book is '
                                                       'unavailable.")\n'
                                                       '\n'
                                                       '    book = next((entry for entry in books if '
                                                       'entry["id"] == updated["active"]), None)\n'
                                                       '    if book is None:\n'
                                                       '        raise ValueError("Open a coloring book '
                                                       'first.")\n'
                                                       '    pages = book["pages"]\n'
                                                       '    additions = []\n'
                                                       '    if operation == "add":\n'
                                                       '        scenes = action.get("scenes")\n'
                                                       '        if not isinstance(scenes, list) or not '
                                                       'scenes or any(not isinstance(key, str) for key in '
                                                       'scenes):\n'
                                                       '            raise ValueError("Select at least one '
                                                       'scene.")\n'
                                                       '        if any(key not in scene_titles for key in '
                                                       'scenes):\n'
                                                       '            raise ValueError("Some selected scenes '
                                                       'are no longer available.")\n'
                                                       '        selected = set(scenes)\n'
                                                       '        for key, title in scene_titles.items():\n'
                                                       '            if key in selected:\n'
                                                       '                additions.append(_page(key, title))\n'
                                                       '    elif operation == "blank":\n'
                                                       '        additions.append(_page())\n'
                                                       '    elif operation == "book_difficulty":\n'
                                                       '        difficulty = action.get("value")\n'
                                                       '        if difficulty not in DIFFICULTIES:\n'
                                                       '            raise ValueError("Choose a valid '
                                                       'difficulty.")\n'
                                                       '        book["difficulty"] = difficulty\n'
                                                       '        return updated\n'
                                                       '    else:\n'
                                                       '        index = next((i for i, page in '
                                                       'enumerate(pages) if page["id"] == '
                                                       'action.get("page")), None)\n'
                                                       '        if index is None:\n'
                                                       '            raise ValueError("This page is '
                                                       'unavailable.")\n'
                                                       '        page = pages[index]\n'
                                                       '        if operation == "select":\n'
                                                       '            book["selected"] = page["id"]\n'
                                                       '        elif operation == "duplicate":\n'
                                                       '            duplicate = deepcopy(page)\n'
                                                       '            duplicate["id"] = uuid4().hex\n'
                                                       '            if len(pages) >= 600:\n'
                                                       '                raise ValueError("A coloring book '
                                                       'can contain up to 600 pages.")\n'
                                                       '            pages.insert(index + 1, duplicate)\n'
                                                       '            book["selected"] = duplicate["id"]\n'
                                                       '        elif operation == "exclude":\n'
                                                       '            page["included"] = not page["included"]\n'
                                                       '        elif operation == "remove":\n'
                                                       '            pages.pop(index)\n'
                                                       '            if book["selected"] == page["id"]:\n'
                                                       '                book["selected"] = pages[min(index, '
                                                       'len(pages) - 1)]["id"] if pages else None\n'
                                                       '        elif operation == "move":\n'
                                                       '            where = action.get("where")\n'
                                                       '            if where == "up" or where == "down":\n'
                                                       '                destination = index + (-1 if where '
                                                       '== "up" else 1)\n'
                                                       '                destination = max(0, min(len(pages) '
                                                       '- 1, destination))\n'
                                                       '            else:\n'
                                                       '                destination = next((i for i, target '
                                                       'in enumerate(pages) if target["id"] == '
                                                       'action.get("target")), None)\n'
                                                       '                if destination is None:\n'
                                                       '                    raise ValueError("The '
                                                       'destination page is unavailable.")\n'
                                                       '            pages.insert(destination, '
                                                       'pages.pop(index))\n'
                                                       '            book["selected"] = page["id"]\n'
                                                       '        elif operation == "page_difficulty":\n'
                                                       '            value = action.get("value")\n'
                                                       '            if value != "" and value not in '
                                                       'DIFFICULTIES:\n'
                                                       '                raise ValueError("Choose a valid '
                                                       'difficulty.")\n'
                                                       '            page["difficulty"] = value\n'
                                                       '        else:\n'
                                                       '            raise ValueError("Unknown coloring book '
                                                       'action.")\n'
                                                       '\n'
                                                       '    if additions:\n'
                                                       '        if len(pages) + len(additions) > 600:\n'
                                                       '            raise ValueError("A coloring book can '
                                                       'contain up to 600 pages.")\n'
                                                       '        pages.extend(additions)\n'
                                                       '        book["selected"] = additions[0]["id"]\n'
                                                       '    return updated\n'
                                                       '\n'
                                                       '\n'
                                                       '# MANUAL TESTS\n'
                                                       '# Create a story draft. Add scenes, duplicate one '
                                                       'and move it above the original.\n'
                                                       '# Exclude one page, remove another and verify the '
                                                       'source scenes are unchanged.\n',
 'src/fable_realm/infrastructure/coloring_book_drafts.sql': 'CREATE TABLE IF NOT EXISTS coloring_book_drafts '
                                                            '(\n'
                                                            '    project_id TEXT PRIMARY KEY REFERENCES '
                                                            'story_projects(id) ON DELETE CASCADE,\n'
                                                            '    revision BIGINT NOT NULL,\n'
                                                            '    state JSONB NOT NULL\n'
                                                            ');\n',
 'src/fable_realm/infrastructure/coloring_book_repository.py': '"""Persist coloring book drafts under the '
                                                               'owning story project."""\n'
                                                               'from pathlib import Path\n'
                                                               '\n'
                                                               'from psycopg2.extras import Json\n'
                                                               '\n'
                                                               'from ..application.coloring_book_state '
                                                               'import apply_coloring_action, '
                                                               'new_coloring_state\n'
                                                               'from .database_connection import '
                                                               'get_connection\n'
                                                               '\n'
                                                               '\n'
                                                               'def coloring_book_drafts(project_id, '
                                                               'user_id, action=None, scene_titles=None):\n'
                                                               '    connection = get_connection()\n'
                                                               '    try:\n'
                                                               '        with connection, connection.cursor() '
                                                               'as cursor:\n'
                                                               '            cursor.execute(\n'
                                                               '                "SELECT id FROM '
                                                               'story_projects WHERE id = %s AND user_id = '
                                                               '%s FOR UPDATE",\n'
                                                               '                (str(project_id), user_id),\n'
                                                               '            )\n'
                                                               '            if cursor.fetchone() is None:\n'
                                                               '                raise ValueError("This story '
                                                               'project is unavailable.")\n'
                                                               '\n'
                                                               '            cursor.execute("SELECT '
                                                               'to_regclass(\'coloring_book_drafts\')")\n'
                                                               '            if cursor.fetchone()[0] is '
                                                               'None:\n'
                                                               '                if action is None:\n'
                                                               '                    return 0, '
                                                               'new_coloring_state()\n'
                                                               '                cursor.execute("SELECT '
                                                               'pg_advisory_xact_lock(615283930)")\n'
                                                               '                schema = '
                                                               'Path(__file__).with_name("coloring_book_drafts.sql")\n'
                                                               '                '
                                                               'cursor.execute(schema.read_text(encoding="utf-8"))\n'
                                                               '\n'
                                                               '            cursor.execute("SELECT revision, '
                                                               'state FROM coloring_book_drafts WHERE '
                                                               'project_id = %s", (str(project_id),))\n'
                                                               '            record = cursor.fetchone()\n'
                                                               '            revision, state = record if '
                                                               'record else (0, new_coloring_state())\n'
                                                               '            if action is None:\n'
                                                               '                return revision, state\n'
                                                               '            if action.get("revision") != '
                                                               'revision:\n'
                                                               '                raise ValueError("This draft '
                                                               'changed in another tab. The latest version '
                                                               'has been opened.")\n'
                                                               '            state = '
                                                               'apply_coloring_action(state, action, '
                                                               'scene_titles)\n'
                                                               '            next_revision = revision + 1\n'
                                                               '            cursor.execute("""\n'
                                                               '                INSERT INTO '
                                                               'coloring_book_drafts (project_id, revision, '
                                                               'state)\n'
                                                               '                VALUES (%s, %s, %s)\n'
                                                               '                ON CONFLICT (project_id) DO '
                                                               'UPDATE SET revision = EXCLUDED.revision, '
                                                               'state = EXCLUDED.state\n'
                                                               '            """, (str(project_id), '
                                                               'next_revision, Json(state)))\n'
                                                               '            return next_revision, state\n'
                                                               '    finally:\n'
                                                               '        connection.close()\n'
                                                               '\n'
                                                               '\n'
                                                               '# MANUAL TESTS\n'
                                                               '# Create a draft, restart Streamlit, and '
                                                               'reopen the same project and page.\n'
                                                               '# Open two sessions, edit the draft in the '
                                                               'first, then verify the stale edit is '
                                                               'rejected in the second.\n',
 'src/fable_realm/ui/assets/interface/coloring_book_layout.html': '<style>\n'
                                                                  '.rr-coloring-panel {\n'
                                                                  '    display: grid;\n'
                                                                  '    gap: 12px;\n'
                                                                  '    align-content: start;\n'
                                                                  '    height: 100%;\n'
                                                                  '    overflow: auto;\n'
                                                                  '    padding: 10px;\n'
                                                                  '}\n'
                                                                  '.rr-coloring-panel h3 { margin: 0 0 7px; '
                                                                  'color: #e2e8fb; font-size: .9rem; }\n'
                                                                  '.rr-coloring-panel p { margin: 5px 0; }\n'
                                                                  '.rr-coloring-panel '
                                                                  ':is(button,input:not([type=checkbox]),select) '
                                                                  '{\n'
                                                                  '    background: #171d2a; color: #eaf0ff; '
                                                                  'border: 1px solid #5b6277;\n'
                                                                  '    border-radius: 4px; padding: 6px 9px; '
                                                                  'font: inherit; min-width: 0;\n'
                                                                  '}\n'
                                                                  '.rr-coloring-panel :is(button,summary) { '
                                                                  'cursor: pointer; }\n'
                                                                  '.rr-coloring-panel button:disabled { '
                                                                  'opacity: .48; cursor: default; }\n'
                                                                  '.rr-coloring-panel '
                                                                  'button:is(:hover,[aria-current=page]):not(:disabled) '
                                                                  '{ background: #2a3248; border-color: '
                                                                  '#e3b976; }\n'
                                                                  '.rr-coloring-panel :focus-visible { '
                                                                  'outline: 2px solid #e3b976; '
                                                                  'outline-offset: 1px; }\n'
                                                                  '.rr-coloring-panel section { background: '
                                                                  '#121622; padding: 10px; border: 1px solid '
                                                                  '#465069; border-radius: 6px; }\n'
                                                                  '.rr-coloring-panel label { display: grid; '
                                                                  'gap: 4px; margin: 6px 0; }\n'
                                                                  '.rr-coloring-panel .rr-coloring-choice { '
                                                                  'display: flex; gap: 8px; align-items: '
                                                                  'flex-start; }\n'
                                                                  '.rr-coloring-actions { display: flex; '
                                                                  'gap: 6px; flex-wrap: wrap; margin-top: '
                                                                  '7px; }\n'
                                                                  '.rr-coloring-order { display: grid; gap: '
                                                                  '4px; padding: 0; margin: 4px 0; '
                                                                  'list-style: none; }\n'
                                                                  '.rr-coloring-order li { display: block; '
                                                                  'min-width: 0; }\n'
                                                                  '.rr-coloring-order button { display: '
                                                                  'grid; width: 100%; text-align: left; }\n'
                                                                  '.rr-coloring-order small { opacity: .8; '
                                                                  '}\n'
                                                                  '.rr-coloring-order .rr-drop-target { '
                                                                  'outline: 2px solid #e3b976; '
                                                                  'outline-offset: -2px; }\n'
                                                                  '.rr-coloring-status { color: #c1ccdf; }\n'
                                                                  '</style>\n',
 'src/fable_realm/ui/coloring_book_frontend/index.html': '<!doctype html>\n'
                                                         '<html lang="en">\n'
                                                         '<head>\n'
                                                         '<meta charset="utf-8">\n'
                                                         '<title>Coloring Book</title>\n'
                                                         '<style>\n'
                                                         '* { box-sizing: border-box; }\n'
                                                         'html, body { height: 100%; margin: 0; }\n'
                                                         'body { display: grid; grid-template-rows: '
                                                         'minmax(0,1fr) auto; background:#0e121b; '
                                                         'color:#e4e9f9; font: 14px system-ui, sans-serif; '
                                                         '}\n'
                                                         '#stage { min-height: 0; overflow: auto; display: '
                                                         'grid; justify-items: center; align-content: start; '
                                                         'padding: clamp(12px, 3vw, 36px); }\n'
                                                         '#paper { width: min(100%, 430px, calc((100dvh - '
                                                         '125px) * .707)); aspect-ratio: 210 / 297; '
                                                         'min-width: min(160px,100%); background: #fffdfa; '
                                                         'color: #26272b; padding: 6%; box-shadow: 0 15px '
                                                         '40px #0008; position: relative; }\n'
                                                         '#paper.zoom { width: min(100%, 670px); }\n'
                                                         '#paper.empty { display: grid; align-content: '
                                                         'center; text-align: center; }\n'
                                                         'h1 { margin: 0; font: 600 clamp(17px, 3vw, 26px) '
                                                         'Georgia, serif; overflow-wrap: anywhere; }\n'
                                                         '#visual { min-height: 0; height: calc(100% - '
                                                         '34px); display:grid; place-items:center; '
                                                         'overflow:hidden; }\n'
                                                         '#visual img { width: 100%; height: 100%; '
                                                         'object-fit: contain; min-height: 0; }\n'
                                                         '#visual p { text-align:center; }\n'
                                                         '#paper.empty #visual { height: auto; }\n'
                                                         '#caption { position: absolute; bottom: 9px; left: '
                                                         '8%; right: 8%; text-align: center; font-size: '
                                                         '11px; }\n'
                                                         'nav { display: flex; flex-wrap: wrap; '
                                                         'justify-content: center; gap: 7px; align-items: '
                                                         'center; padding: 7px; border-top: 1px solid '
                                                         '#5b4b37; }\n'
                                                         'button { font: inherit; color: #f2e5cf; '
                                                         'background: #1c2433; border: 1px solid #596478; '
                                                         'border-radius: 4px; padding: 4px 9px; cursor: '
                                                         'pointer; }\n'
                                                         'button:disabled { cursor: default; opacity: .45; '
                                                         '}\n'
                                                         'button:focus-visible { outline: 2px solid #e3b976; '
                                                         'outline-offset: 2px; }\n'
                                                         '</style>\n'
                                                         '</head>\n'
                                                         '<body>\n'
                                                         '<main id="stage"><article id="paper"><h1 '
                                                         'id="page-title"></h1><div id="visual"></div><small '
                                                         'id="caption"></small></article></main>\n'
                                                         '<nav aria-label="Coloring book navigation">\n'
                                                         '    <button id="previous" type="button" '
                                                         'aria-label="Previous page">‹</button>\n'
                                                         '    <output id="position" '
                                                         'aria-live="polite"></output>\n'
                                                         '    <button id="next" type="button" '
                                                         'aria-label="Next page">›</button>\n'
                                                         '    <button id="fit" type="button" '
                                                         'aria-pressed="true">Fit</button>\n'
                                                         '    <button id="fullscreen" '
                                                         'type="button">Fullscreen</button>\n'
                                                         '</nav>\n'
                                                         '<script src="workspace.js"></script>\n'
                                                         '</body></html>\n',
 'src/fable_realm/ui/coloring_book_frontend/workspace.js': 'const host = window.parent;\n'
                                                           'const shell = host.document;\n'
                                                           'const own = document;\n'
                                                           'const listeners = new AbortController();\n'
                                                           'const options = {signal: listeners.signal};\n'
                                                           'let data;\n'
                                                           "let pending = '';\n"
                                                           'let timeout = 0;\n'
                                                           "let message = '';\n"
                                                           'let mounted;\n'
                                                           "let dragging = '';\n"
                                                           'let lastControl;\n'
                                                           'let openAddScenes = false;\n'
                                                           '\n'
                                                           "function node(tag, value = '', className = '', "
                                                           'doc = shell) {\n'
                                                           '    const element = doc.createElement(tag);\n'
                                                           '    if (value) element.textContent = value;\n'
                                                           '    if (className) element.className = '
                                                           'className;\n'
                                                           '    return element;\n'
                                                           '}\n'
                                                           '\n'
                                                           'function send(type, extra = {}) {\n'
                                                           '    host.postMessage({isStreamlitMessage: true, '
                                                           "type: 'streamlit:' + type, ...extra}, "
                                                           'location.origin);\n'
                                                           '}\n'
                                                           '\n'
                                                           'function activeBook() {\n'
                                                           '    return data.state.books.find(book => book.id '
                                                           '=== data.state.active);\n'
                                                           '}\n'
                                                           '\n'
                                                           'function selectedPage() {\n'
                                                           '    const book = activeBook();\n'
                                                           '    return book?.pages.find(page => page.id === '
                                                           'book.selected);\n'
                                                           '}\n'
                                                           '\n'
                                                           'function request(op, fields = {}, control = '
                                                           'null) {\n'
                                                           '    if (!data || pending || (data.unavailable && '
                                                           "op !== 'refresh')) return;\n"
                                                           '    const bytes = '
                                                           'host.crypto.getRandomValues(new '
                                                           'Uint8Array(16));\n'
                                                           '    bytes[6] = (bytes[6] & 15) | 64;\n'
                                                           '    bytes[8] = (bytes[8] & 63) | 128;\n'
                                                           '    const hex = Array.from(bytes, byte => '
                                                           "byte.toString(16).padStart(2, '0')).join('');\n"
                                                           '    pending = [hex.slice(0, 8), hex.slice(8, '
                                                           '12), hex.slice(12, 16), hex.slice(16, 20), '
                                                           "hex.slice(20)].join('-');\n"
                                                           '    lastControl = control?.dataset.colorAction '
                                                           "|| '';\n"
                                                           '    if (mounted) {\n'
                                                           '        openAddScenes = '
                                                           "mounted.querySelector('[data-color-add]')?.open "
                                                           '|| false;\n'
                                                           "        mounted.setAttribute('aria-busy', "
                                                           "'true');\n"
                                                           '        '
                                                           "mounted.querySelector('[role=status]').textContent "
                                                           "= 'Saving…';\n"
                                                           '    }\n'
                                                           "    send('setComponentValue', {\n"
                                                           "        dataType: 'json', value: {scope: "
                                                           'data.scope, revision: data.revision, op, id: '
                                                           'pending, ...fields},\n'
                                                           '    });\n'
                                                           '    timeout = setTimeout(() => {\n'
                                                           "        pending = '';\n"
                                                           "        message = 'No response. Retry storage to "
                                                           "check the latest draft.';\n"
                                                           '        renderPanel();\n'
                                                           '    }, 14000);\n'
                                                           '}\n'
                                                           '\n'
                                                           'function actionButton(label, op, invoke, '
                                                           'disabled = false) {\n'
                                                           "    const button = node('button', label);\n"
                                                           "    button.type = 'button';\n"
                                                           '    button.dataset.colorAction = op;\n'
                                                           '    button.disabled = disabled || '
                                                           'data.unavailable;\n'
                                                           "    button.addEventListener('click', () => "
                                                           'invoke(button));\n'
                                                           '    return button;\n'
                                                           '}\n'
                                                           '\n'
                                                           "function dropdown(label, choices, current = '') "
                                                           '{\n'
                                                           "    const field = node('label', label);\n"
                                                           "    const select = node('select');\n"
                                                           '    for (const [value, caption] of choices) {\n'
                                                           "        const option = node('option', caption);\n"
                                                           '        option.value = value;\n'
                                                           '        select.append(option);\n'
                                                           '    }\n'
                                                           '    select.value = current;\n'
                                                           '    field.append(select);\n'
                                                           '    return [field, select];\n'
                                                           '}\n'
                                                           '\n'
                                                           'function section(label) {\n'
                                                           "    const element = node('section');\n"
                                                           "    element.append(node('h3', label));\n"
                                                           '    return element;\n'
                                                           '}\n'
                                                           '\n'
                                                           'function projectPanel(book) {\n'
                                                           "    const panel = section('Coloring books');\n"
                                                           '    if (data.state.books.length) {\n'
                                                           '        const choices = '
                                                           'data.state.books.map(item => [item.id, '
                                                           'item.title]);\n'
                                                           "        const [label, select] = dropdown('Open "
                                                           "project', choices, book?.id);\n"
                                                           '        select.disabled = data.unavailable;\n'
                                                           "        select.addEventListener('change', () => "
                                                           "request('open', {book: select.value}));\n"
                                                           '        panel.append(label);\n'
                                                           '    }\n'
                                                           "    const form = node('details');\n"
                                                           '    form.open = !book && !data.unavailable;\n'
                                                           "    const title = node('input');\n"
                                                           "    title.type = 'text';\n"
                                                           '    title.maxLength = 100;\n'
                                                           "    title.value = (data.title + ' Coloring "
                                                           "Book').slice(0, 100);\n"
                                                           "    const titleLabel = node('label', 'Title');\n"
                                                           '    titleLabel.append(title);\n'
                                                           "    const [modeLabel, mode] = dropdown('Project "
                                                           "type', [\n"
                                                           "        ['story', 'Story Coloring Book · all "
                                                           "scenes in story order'],\n"
                                                           "        ['collection', 'Collection · add your "
                                                           "chosen scenes'],\n"
                                                           "        ['custom', 'Custom · start with a blank "
                                                           "page'],\n"
                                                           "    ], 'story');\n"
                                                           '    const [difficultyLabel, difficulty] = '
                                                           "dropdown('Difficulty', "
                                                           'data.difficulties.map(item => [item, item]), '
                                                           "'Standard');\n"
                                                           "    form.append(node('summary', 'New coloring "
                                                           "book'), titleLabel, modeLabel, difficultyLabel,\n"
                                                           "        actionButton('Create coloring book', "
                                                           "'create', control => {\n"
                                                           '            if (!title.value.trim()) {\n'
                                                           "                title.setCustomValidity('Enter a "
                                                           "coloring book title.');\n"
                                                           '                title.reportValidity();\n'
                                                           '                return;\n'
                                                           '            }\n'
                                                           "            request('create', {title: "
                                                           'title.value, kind: mode.value, difficulty: '
                                                           'difficulty.value}, control);\n'
                                                           '        }));\n'
                                                           "    title.addEventListener('input', () => "
                                                           "title.setCustomValidity(''));\n"
                                                           '    panel.append(form);\n'
                                                           '    return panel;\n'
                                                           '}\n'
                                                           '\n'
                                                           'function pageCollection(book) {\n'
                                                           "    const panel = section('Page collection');\n"
                                                           "    const list = node('ol', '', "
                                                           "'rr-coloring-order');\n"
                                                           '    for (const [index, page] of '
                                                           'book.pages.entries()) {\n'
                                                           '        const scene = data.scenes.find(item => '
                                                           'item.id === page.source.id);\n'
                                                           "        const item = node('li');\n"
                                                           '        const pick = actionButton((index + 1) + '
                                                           "'. ' + page.title, 'select', button =>\n"
                                                           "            request('select', {page: page.id}, "
                                                           'button));\n'
                                                           '        if (page.id === book.selected) '
                                                           "pick.setAttribute('aria-current', 'page');\n"
                                                           "        let status = 'Awaiting outline';\n"
                                                           "        if (page.source.kind === 'blank') status "
                                                           "= 'Blank page';\n"
                                                           "        else if (!scene) status = 'Scene "
                                                           "unavailable';\n"
                                                           '        else if (!scene.illustrated) status = '
                                                           "'Scene has no illustration';\n"
                                                           "        if (!page.included) status += ' · "
                                                           "Excluded';\n"
                                                           "        pick.append(node('small', (scene ? "
                                                           "scene.chapter + ' · ' : '') + status));\n"
                                                           '        item.draggable = !data.unavailable;\n'
                                                           "        item.addEventListener('dragstart', event "
                                                           '=> {\n'
                                                           '            dragging = page.id;\n'
                                                           '            '
                                                           "event.dataTransfer.setData('text/plain', "
                                                           "'coloring-page');\n"
                                                           '            event.dataTransfer.effectAllowed = '
                                                           "'move';\n"
                                                           '        });\n'
                                                           "        item.addEventListener('dragend', () => { "
                                                           "dragging = ''; });\n"
                                                           "        item.addEventListener('dragover', event "
                                                           '=> {\n'
                                                           '            if (dragging && dragging !== '
                                                           'page.id) {\n'
                                                           '                event.preventDefault();\n'
                                                           '                '
                                                           "item.classList.add('rr-drop-target');\n"
                                                           '            }\n'
                                                           '        });\n'
                                                           "        item.addEventListener('dragleave', () => "
                                                           "item.classList.remove('rr-drop-target'));\n"
                                                           "        item.addEventListener('drop', event => "
                                                           '{\n'
                                                           '            '
                                                           "item.classList.remove('rr-drop-target');\n"
                                                           '            if (!dragging || dragging === '
                                                           'page.id) return;\n'
                                                           '            event.preventDefault();\n'
                                                           "            request('move', {page: dragging, "
                                                           'target: page.id});\n'
                                                           "            dragging = '';\n"
                                                           '        });\n'
                                                           '        item.append(pick);\n'
                                                           '        list.append(item);\n'
                                                           '    }\n'
                                                           '    panel.append(list);\n'
                                                           '    if (!book.pages.length) '
                                                           "panel.append(node('p', 'Add scenes or a blank "
                                                           "page to start.'));\n"
                                                           '\n'
                                                           "    const picker = node('details');\n"
                                                           "    picker.dataset.colorAdd = '';\n"
                                                           '    picker.open = openAddScenes || '
                                                           '!book.pages.length;\n'
                                                           "    picker.append(node('summary', 'Add scenes "
                                                           "from this story'));\n"
                                                           '    const selections = [];\n'
                                                           '    let lastChapter;\n'
                                                           '    for (const scene of data.scenes) {\n'
                                                           '        if (scene.chapter !== lastChapter) {\n'
                                                           "            picker.append(node('h4', "
                                                           'scene.chapter));\n'
                                                           '            lastChapter = scene.chapter;\n'
                                                           '        }\n'
                                                           "        const label = node('label', '', "
                                                           "'rr-coloring-choice');\n"
                                                           "        const check = node('input');\n"
                                                           "        check.type = 'checkbox';\n"
                                                           '        check.value = scene.id;\n'
                                                           "        label.append(check, node('span', "
                                                           "scene.title + (scene.illustrated ? '' : ' · No "
                                                           "illustration')));\n"
                                                           '        selections.push(check);\n'
                                                           '        picker.append(label);\n'
                                                           '    }\n'
                                                           "    const add = actionButton('Add selected "
                                                           "scenes', 'add', control => {\n"
                                                           '        const scenes = selections.filter(check '
                                                           '=> check.checked).map(check => check.value);\n'
                                                           '        if (!scenes.length) return;\n'
                                                           "        request('add', {scenes}, control);\n"
                                                           '    }, true);\n'
                                                           "    picker.addEventListener('change', () => { "
                                                           'add.disabled = !selections.some(check => '
                                                           'check.checked) || data.unavailable; });\n'
                                                           '    picker.append(add);\n'
                                                           "    panel.append(picker, actionButton('Add blank "
                                                           "page', 'blank', control => request('blank', {}, "
                                                           'control)));\n'
                                                           '    return panel;\n'
                                                           '}\n'
                                                           '\n'
                                                           'function management(book, page) {\n'
                                                           "    const panel = section('Page management');\n"
                                                           '    const choices = data.difficulties.map(item '
                                                           '=> [item, item]);\n'
                                                           '    const [levelLabel, level] = '
                                                           "dropdown('Project difficulty', choices, "
                                                           'book.difficulty);\n'
                                                           "    level.addEventListener('change', () => "
                                                           "request('book_difficulty', {value: "
                                                           'level.value}));\n'
                                                           '    level.disabled = data.unavailable;\n'
                                                           '    panel.append(levelLabel);\n'
                                                           '    if (!page) return panel;\n'
                                                           '    const [overrideLabel, override] = '
                                                           "dropdown('Page difficulty', [['', 'Use project "
                                                           "difficulty'], ...choices], page.difficulty);\n"
                                                           "    override.addEventListener('change', () => "
                                                           "request('page_difficulty', {page: page.id, "
                                                           'value: override.value}));\n'
                                                           '    override.disabled = data.unavailable;\n'
                                                           '    panel.append(overrideLabel);\n'
                                                           '    const index = book.pages.indexOf(page);\n'
                                                           "    const actions = node('div', '', "
                                                           "'rr-coloring-actions');\n"
                                                           '    const pageAction = (op, other = {}) => '
                                                           'control => request(op, {page: page.id, '
                                                           '...other}, control);\n'
                                                           '    actions.append(\n'
                                                           "        actionButton('Move up', 'up', "
                                                           "pageAction('move', {where: 'up'}), index === "
                                                           '0),\n'
                                                           "        actionButton('Move down', 'down', "
                                                           "pageAction('move', {where: 'down'}), index === "
                                                           'book.pages.length - 1),\n'
                                                           "        actionButton('Duplicate', 'duplicate', "
                                                           "pageAction('duplicate')),\n"
                                                           "        actionButton(page.included ? 'Exclude' : "
                                                           "'Include', 'exclude', pageAction('exclude')),\n"
                                                           "        actionButton('Remove…', "
                                                           "'remove-confirm', control => {\n"
                                                           '            '
                                                           "control.replaceWith(actionButton('Confirm "
                                                           "removal', 'remove', pageAction('remove')),\n"
                                                           "                actionButton('Cancel', 'cancel', "
                                                           '() => renderPanel()));\n'
                                                           '            '
                                                           'actions.querySelector(\'[data-color-action="remove"]\').focus();\n'
                                                           '        }),\n'
                                                           '    );\n'
                                                           '    panel.append(actions);\n'
                                                           '    return panel;\n'
                                                           '}\n'
                                                           '\n'
                                                           'function renderPanel() {\n'
                                                           '    if (!data || !mounted?.isConnected) return;\n'
                                                           '    const book = activeBook();\n'
                                                           '    const page = selectedPage();\n'
                                                           "    const status = node('p', message || "
                                                           "data.message, 'rr-coloring-status');\n"
                                                           "    status.setAttribute('role', 'status');\n"
                                                           '    mounted.replaceChildren(status, '
                                                           'projectPanel(book));\n'
                                                           "    const retry = node('button', 'Retry "
                                                           "storage');\n"
                                                           "    retry.type = 'button';\n"
                                                           "    retry.addEventListener('click', () => "
                                                           "request('refresh'));\n"
                                                           '    if (data.unavailable || message || '
                                                           'data.message) mounted.append(retry);\n'
                                                           '    if (book) {\n'
                                                           '        mounted.append(pageCollection(book), '
                                                           'management(book, page));\n'
                                                           '        const count = book.pages.filter(item => '
                                                           'item.included).length;\n'
                                                           "        const collection = section('Collection "
                                                           "status');\n"
                                                           "        collection.append(node('p', count + ' "
                                                           "included · ' + (book.pages.length - count) + ' "
                                                           "excluded'));\n"
                                                           '        mounted.append(collection);\n'
                                                           '    }\n'
                                                           "    mounted.setAttribute('aria-busy', "
                                                           'String(Boolean(pending)));\n'
                                                           '    if (lastControl) {\n'
                                                           '        const button = '
                                                           'mounted.querySelector(\'[data-color-action="\' + '
                                                           'lastControl + \'"]:enabled\');\n'
                                                           '        if (button && shell.activeElement === '
                                                           'shell.body) button.focus({preventScroll: '
                                                           'true});\n'
                                                           "        lastControl = '';\n"
                                                           '    }\n'
                                                           '}\n'
                                                           '\n'
                                                           'function bindPanel() {\n'
                                                           '    if (!data) return;\n'
                                                           '    const panel = '
                                                           'shell.querySelector(\'.rr-coloring-panel[data-coloring-scope="\' '
                                                           '+ data.scope + \'"]\');\n'
                                                           '    if (!panel || panel === mounted) return;\n'
                                                           '    mounted = panel;\n'
                                                           '    renderPanel();\n'
                                                           '}\n'
                                                           '\n'
                                                           'function renderPreview() {\n'
                                                           '    const book = activeBook();\n'
                                                           '    const page = selectedPage();\n'
                                                           '    const scene = page && data.scenes.find(item '
                                                           '=> item.id === page.source.id);\n'
                                                           "    const paper = own.getElementById('paper');\n"
                                                           '    const visual = '
                                                           "own.getElementById('visual');\n"
                                                           "    own.getElementById('page-title').textContent "
                                                           "= page?.title || book?.title || 'Coloring "
                                                           "Book';\n"
                                                           '    visual.replaceChildren();\n'
                                                           "    paper.classList.toggle('empty', "
                                                           '!data.image);\n'
                                                           '    if (data.image && page) {\n'
                                                           "        const image = node('img', '', '', own);\n"
                                                           '        image.src = data.image;\n'
                                                           "        image.alt = 'Original illustration for ' "
                                                           '+ page.title;\n'
                                                           '        visual.append(image);\n'
                                                           '    } else {\n'
                                                           "        let description = 'Create a coloring "
                                                           "book from the Pages tab in TARS.';\n"
                                                           "        if (book && !page) description = 'Add a "
                                                           "scene or blank page in TARS.';\n"
                                                           "        if (page?.source.kind === 'scene') "
                                                           "description = scene ? 'No illustration is "
                                                           "available for this scene.' : 'The source scene "
                                                           "is unavailable.';\n"
                                                           "        if (page?.source.kind === 'blank') "
                                                           "description = '';\n"
                                                           "        if (description) visual.append(node('p', "
                                                           "description, '', own));\n"
                                                           '    }\n'
                                                           "    own.getElementById('caption').textContent = "
                                                           "page ? (data.image ? 'Original illustration' : "
                                                           "'') +\n"
                                                           "        (!page.included ? (data.image ? ' · ' : "
                                                           "'') + 'Excluded' : '') : '';\n"
                                                           '    const index = book && page ? '
                                                           'book.pages.indexOf(page) : -1;\n'
                                                           "    own.getElementById('position').textContent = "
                                                           "index < 0 ? 'No pages' : (index + 1) + ' / ' + "
                                                           'book.pages.length;\n'
                                                           "    own.getElementById('previous').disabled = "
                                                           'index <= 0;\n'
                                                           "    own.getElementById('next').disabled = index "
                                                           '< 0 || index >= book.pages.length - 1;\n'
                                                           '}\n'
                                                           '\n'
                                                           'function turn(direction) {\n'
                                                           '    if (!data) return;\n'
                                                           '    const book = activeBook();\n'
                                                           '    const index = '
                                                           'book?.pages.indexOf(selectedPage());\n'
                                                           '    const next = index === undefined ? null : '
                                                           'book.pages[index + direction];\n'
                                                           "    if (next) request('select', {page: "
                                                           'next.id});\n'
                                                           '}\n'
                                                           '\n'
                                                           "own.getElementById('previous').onclick = () => "
                                                           'turn(-1);\n'
                                                           "own.getElementById('next').onclick = () => "
                                                           'turn(1);\n'
                                                           "own.getElementById('fit').onclick = event => {\n"
                                                           '    const zoom = '
                                                           "own.getElementById('paper').classList.toggle('zoom');\n"
                                                           '    event.currentTarget.textContent = zoom ? '
                                                           "'Fit' : 'Zoom';\n"
                                                           '    '
                                                           "event.currentTarget.setAttribute('aria-pressed', "
                                                           'String(!zoom));\n'
                                                           '};\n'
                                                           "own.getElementById('fit').textContent = 'Zoom';\n"
                                                           "own.getElementById('fullscreen').onclick = async "
                                                           '() => {\n'
                                                           '    try {\n'
                                                           '        if (shell.fullscreenElement) await '
                                                           'shell.exitFullscreen();\n'
                                                           '        else await '
                                                           "window.frameElement.closest('.st-key-rr_book').requestFullscreen();\n"
                                                           '    } catch (_) { /* The browser may restrict '
                                                           'fullscreen. */ }\n'
                                                           '};\n'
                                                           "own.addEventListener('keydown', event => {\n"
                                                           '    if (!data || event.altKey || event.ctrlKey '
                                                           '|| event.metaKey) return;\n'
                                                           "    if (event.key === 'ArrowLeft') turn(-1);\n"
                                                           "    if (event.key === 'ArrowRight') turn(1);\n"
                                                           '}, options);\n'
                                                           '\n'
                                                           'const observer = new '
                                                           'MutationObserver(bindPanel);\n'
                                                           'observer.observe(shell.body, {subtree: true, '
                                                           'childList: true});\n'
                                                           "window.addEventListener('pagehide', () => {\n"
                                                           '    observer.disconnect();\n'
                                                           '    clearTimeout(timeout);\n'
                                                           '    listeners.abort();\n'
                                                           '}, {once: true});\n'
                                                           '\n'
                                                           "window.addEventListener('message', event => {\n"
                                                           '    if (event.source !== host || event.origin '
                                                           '!== location.origin ||\n'
                                                           "        event.data?.type !== 'streamlit:render') "
                                                           'return;\n'
                                                           '    const previousData = data;\n'
                                                           '    data = event.data.args;\n'
                                                           '    const panelChanged = !previousData || '
                                                           'previousData.revision !== data.revision ||\n'
                                                           '        previousData.ack !== data.ack || '
                                                           'previousData.message !== data.message ||\n'
                                                           '        previousData.unavailable !== '
                                                           'data.unavailable || previousData.title !== '
                                                           'data.title ||\n'
                                                           '        JSON.stringify(previousData.scenes) !== '
                                                           'JSON.stringify(data.scenes);\n'
                                                           '    if (pending && data.ack === pending) {\n'
                                                           '        clearTimeout(timeout);\n'
                                                           "        pending = '';\n"
                                                           "        message = '';\n"
                                                           '    }\n'
                                                           '    renderPreview();\n'
                                                           '    const previous = mounted;\n'
                                                           '    bindPanel();\n'
                                                           '    if (mounted === previous && panelChanged) '
                                                           'renderPanel();\n'
                                                           '}, options);\n'
                                                           "send('componentReady', {apiVersion: 1});\n"
                                                           "send('setFrameHeight', {height: 600});\n",
 'src/fable_realm/ui/coloring_book_page.py': '"""Coloring book workspace embedded beside the Reading Room '
                                             'TARS panel."""\n'
                                             'import logging\n'
                                             'from pathlib import Path\n'
                                             '\n'
                                             'import streamlit as st\n'
                                             'import streamlit.components.v1 as components\n'
                                             '\n'
                                             'from ._assets import read_ui_asset\n'
                                             'from .book_preview import _book_image\n'
                                             'from ..application.coloring_book_state import DIFFICULTIES, '
                                             'new_coloring_state\n'
                                             'from ..infrastructure.coloring_book_repository import '
                                             'coloring_book_drafts\n'
                                             '\n'
                                             '_workspace = components.declare_component(\n'
                                             '    "fable_coloring_book", path=str(Path(__file__).parent / '
                                             '"coloring_book_frontend")\n'
                                             ')\n'
                                             '\n'
                                             '\n'
                                             'def render_coloring_book(title, scenes, load_image, '
                                             'project_id, user_id, scope):\n'
                                             '    scene_items = []\n'
                                             '    scene_titles = {}\n'
                                             '    scene_objects = {}\n'
                                             '    for chapter, scene in scenes:\n'
                                             '        identifier = str(scene.id)\n'
                                             '        caption = scene.title or "Untitled scene"\n'
                                             '        scene_titles[identifier] = caption\n'
                                             '        scene_objects[identifier] = scene\n'
                                             '        scene_items.append({\n'
                                             '            "id": identifier, "title": caption, "chapter": '
                                             'chapter.title or f"Chapter {chapter.number}",\n'
                                             '            "illustrated": scene.illustration_id is not None,\n'
                                             '        })\n'
                                             '\n'
                                             '    storage_key = f"coloring_workspace_{scope}"\n'
                                             '    session = st.session_state.get(storage_key)\n'
                                             '    if session is None:\n'
                                             '        session = _load_coloring_state(project_id, user_id)\n'
                                             '        st.session_state[storage_key] = session\n'
                                             '\n'
                                             '    state = session["state"]\n'
                                             '    book = next((entry for entry in state["books"] if '
                                             'entry["id"] == state["active"]), None)\n'
                                             '    image = ""\n'
                                             '    if book:\n'
                                             '        page = next((item for item in book["pages"] if '
                                             'item["id"] == book["selected"]), None)\n'
                                             '        if page and page["source"]["kind"] == "scene":\n'
                                             '            scene = scene_objects.get(page["source"]["id"])\n'
                                             '            if scene and scene.illustration_id is not None:\n'
                                             '                image = _book_image(load_image(scene), '
                                             'max_size=(1100, 1100))\n'
                                             '\n'
                                             '    st.html(read_ui_asset("book_preview_layout.html"))\n'
                                             '    st.html(read_ui_asset("coloring_book_layout.html"))\n'
                                             '    with st.container(key="rr_book"):\n'
                                             '        action = _workspace(\n'
                                             '            scope=scope, revision=session["revision"], '
                                             'state=state, ack=session.get("ack"),\n'
                                             '            message=session.get("message", ""), '
                                             'unavailable=session.get("unavailable", False),\n'
                                             '            title=title, scenes=scene_items, image=image, '
                                             'difficulties=DIFFICULTIES,\n'
                                             '            key=f"coloring_workspace_widget_{scope}", '
                                             'default=None,\n'
                                             '        )\n'
                                             '    if isinstance(action, dict) and action.get("scope") == '
                                             'scope:\n'
                                             '        identifier = action.get("id")\n'
                                             '        if isinstance(identifier, str) and len(identifier) == '
                                             '36 and identifier != session.get("ack"):\n'
                                             '            st.session_state[storage_key] = '
                                             '_apply_coloring_request(\n'
                                             '                project_id, user_id, action, scene_titles, '
                                             'session\n'
                                             '            )\n'
                                             '            st.rerun()\n'
                                             '\n'
                                             '    return f\'<div class="rr-coloring-panel" '
                                             'data-coloring-scope="{scope}" aria-label="Coloring Book page '
                                             'collection"></div>\'\n'
                                             '\n'
                                             '\n'
                                             'def _load_coloring_state(project_id, user_id):\n'
                                             '    try:\n'
                                             '        revision, state = coloring_book_drafts(project_id, '
                                             'user_id)\n'
                                             '        return {"revision": revision, "state": state}\n'
                                             '    except Exception:\n'
                                             '        logging.getLogger(__name__).exception("Could not read '
                                             'coloring books.")\n'
                                             '        return {"revision": 0, "state": new_coloring_state(), '
                                             '"unavailable": True,\n'
                                             '                "message": "Could not read coloring books. '
                                             'Retry storage to reconnect."}\n'
                                             '\n'
                                             '\n'
                                             'def _apply_coloring_request(project_id, user_id, action, '
                                             'scene_titles, previous):\n'
                                             '    if action.get("op") == "refresh":\n'
                                             '        result = _load_coloring_state(project_id, user_id)\n'
                                             '    else:\n'
                                             '        try:\n'
                                             '            revision, state = coloring_book_drafts(project_id, '
                                             'user_id, action, scene_titles)\n'
                                             '            result = {"revision": revision, "state": state}\n'
                                             '        except ValueError as error:\n'
                                             '            result = _load_coloring_state(project_id, '
                                             'user_id)\n'
                                             '            result["message"] = str(error)\n'
                                             '        except Exception:\n'
                                             '            logging.getLogger(__name__).exception("Could not '
                                             'update coloring book.")\n'
                                             '            result = dict(previous, message="Could not save '
                                             'this change. Retry storage to check the latest draft.")\n'
                                             '    result["ack"] = action["id"]\n'
                                             '    return result\n'
                                             '\n'
                                             '\n'
                                             '# MANUAL TESTS\n'
                                             '# Open Coloring Book from Reading Room and create two '
                                             'independently named projects.\n'
                                             '# Add scenes in a batch, add a blank page, duplicate, reorder '
                                             'and exclude a page.\n'
                                             '# Open BIOS, return to Pages, then switch to Book Preview and '
                                             'back.\n'}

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
    backup=root / datetime.now().strftime("reading_room_10ab_backup_%Y%m%d_%H%M%S_%f")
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
    print("OK - Coloring Book 10A + 10B. Kopia:",backup)

if __name__=="__main__":
    main()

