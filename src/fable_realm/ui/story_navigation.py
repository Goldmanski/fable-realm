"""Story navigation: local browser expansion, Python actions."""
from pathlib import Path
import re
import streamlit as st
import streamlit.components.v1 as components

from src.fable_realm.ui.scrollbars import (
    SCROLLBAR_WIDTH,
    SCROLLBAR_COLOR,
    SCROLLBAR_HOVER_COLOR,
)

_navigation = components.declare_component(
    "fable_story_navigation", path=str(Path(__file__).parent / "story_navigation_frontend")
)


class StoryNavigation:
    def __init__(self, callbacks, scene_title, scene_items, token):
        self.callbacks = callbacks
        self.scene_title = scene_title
        self.scene_items = scene_items
        self.token = token

    def render(self, story, selected_chapter, selected_scene):
        actions = {}
        state = st.session_state
        current = state.get("studio_selected_scene_element") or {}

        def node(key, label, callback=None, args=(), detail=None, action=None, selected=False, children=None, disabled=False):
            if callback:
                actions[key] = (callback, args)
            if action:
                actions[key + ":delete"] = ("action", (action,))
            return dict(key=key, label=label, select=bool(callback), detail=detail,
                        delete=bool(action), selected=selected, children=children, disabled=disabled)

        def add(key, label, action, disabled=False):
            return node(key, "+ " + label.upper(), "action", (action,), disabled=disabled)

        tree = []
        for index, chapter in enumerate(story.chapters or [], 1):
            cid = str(chapter.id)
            scenes = chapter.scenes or []
            scene_nodes = []
            for number, scene in enumerate(scenes, 1):
                sid = str(scene.id)
                categories = []
                for kind, category in self.scene_items(story, scene).items():
                    token = self.token(sid, kind)
                    items = []
                    for item in category["items"]:
                        iid = str(item["id"])
                        items.append(node(self.token(sid, kind, iid), item["title"], "element", (cid, sid, kind, iid),
                            detail=item["detail"], action={"action":"delete","kind":kind,"id":iid,"scene_id":sid},
                            selected=current.get("kind")=="story_element" and current.get("scene_id")==sid and current.get("key")==kind and current.get("element_id")==iid))
                    items.append(add(token+":add", category["add_label"], {"action":"add","kind":kind,"chapter_id":cid,"scene_id":sid}, kind=="relationships" and len(story.characters or [])<2))
                    categories.append(node(token, f'{category["label"]} · {len(category["items"])}', children=items))
                title = self.scene_title(scene, number)
                title = re.sub(r"^Scene\s+\d+\s*[:·–—-]\s*", "", title, flags=re.IGNORECASE)
                scene_label = f"Scene {number:02d}: {title}"
                scene_nodes.append(node(self.token(cid,"scene",sid), scene_label, "scene", (cid,sid), detail=scene.content or "No description", action={"action":"delete","kind":"scene","id":sid,"chapter_id":cid}, selected=selected_scene is not None and str(selected_scene.id)==sid, children=categories))
            scene_nodes.append(add(self.token(cid,"add"), "Add scene", {"action":"add","kind":"scene","chapter_id":cid}))
            tree.append(node(self.token("chapter",cid), f"Chapter {index:02d} · {chapter.title or 'Untitled Chapter'}", "chapter", (cid,str(scenes[0].id) if scenes else None), detail=f"{len(scenes)} scenes", action={"action":"delete","kind":"chapter","id":cid}, selected=selected_chapter is not None and str(selected_chapter.id)==cid, children=scene_nodes))

        tree.append(add("story:add:chapter", "Add chapter", {"action":"add","kind":"chapter"}))

        with st.container(key="story_nav_tree"):
            event = _navigation(
                tree=tree,
                scrollbar={
                    "width": SCROLLBAR_WIDTH,
                    "color": SCROLLBAR_COLOR,
                    "hover_color": SCROLLBAR_HOVER_COLOR,
                },
                key="fable_navigation",
                default=None,
            )
        if isinstance(event, dict) and event.get("nonce") != state.get("story_nav_last_event"):
            state["story_nav_last_event"] = event.get("nonce")
            action = actions.get(event.get("key"))
            if action:
                callback, args = action
                self.callbacks[callback](*args)
                st.rerun()

    @staticmethod
    def styles():
        st.markdown("""<style>
        .st-key-studio_story_structure:has(.st-key-story_nav_layout) {overflow:hidden!important;}
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] {min-height:0!important;overflow:hidden!important;}
        .st-key-story_nav_layout {flex:1 1 0%!important;min-height:0!important;overflow:hidden!important;}
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] > :has(.studio-panel-heading) {flex:0 0 auto!important;}
        .st-key-story_nav_layout {display:flex!important;flex-direction:column!important;height:0!important;max-height:none!important;}
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] {display:flex!important;flex-direction:column!important;flex:1 1 0%!important;min-height:0!important;height:0!important;gap:8px!important;}
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] > :has(.st-key-story_nav_tree) {flex:1 1 0%!important;min-height:0!important;}
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] > :has(.st-key-story_nav_review) {flex:0 0 auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;}
        .st-key-story_nav_tree {flex:1 1 0%!important;min-height:0!important;overflow:hidden!important;}
        .st-key-story_nav_tree :is([data-testid="stVerticalBlock"],[data-testid="stElementContainer"],[data-testid="stCustomComponentV1"]) {height:100%!important;min-height:0!important;overflow:hidden!important;}
        .st-key-story_nav_tree iframe {height:100%!important;min-height:0!important;display:block!important;}
        .st-key-story_nav_review {flex:0 0 auto!important;min-height:0!important;height:auto!important;max-height:none!important;overflow:visible!important;padding-bottom:8px!important;}
        .st-key-story_nav_review > [data-testid="stVerticalBlock"] {height:auto!important;max-height:none!important;overflow:visible!important;}
        .st-key-story_nav_review .studio-review-cascade {height:auto!important;max-height:none!important;overflow:visible!important;padding-bottom:8px!important;}
        .st-key-story_nav_review .studio-review-drawer > summary:focus {
            outline:none!important;
            box-shadow:none!important;
        }
        .st-key-story_nav_review .studio-review-drawer > summary:focus-visible {
            outline:1px solid #5368bc!important;
            outline-offset:2px!important;
            border-radius:4px!important;
        }

        /* Native browser drawer: no Streamlit widget or rerun. */
        .studio-review-drawer > summary {display:flex;align-items:center;justify-content:space-between;gap:6px;cursor:pointer;list-style:none;}
        .studio-review-drawer > summary::-webkit-details-marker {display:none;}
        .studio-review-drawer[open] .studio-review-drawer-chevron {
            display:inline-flex;
            align-items:center;
            justify-content:center;
            width:32px;
            height:25px;
            flex-shrink:0;
            box-sizing:border-box;
            color:#a6b5ff;
            background:#191f36;
            border:1px solid #5368bc;
            border-radius:5px;
            transition:background 150ms ease, box-shadow 150ms ease, transform 150ms ease;
        }
        .studio-review-drawer[open] .studio-review-drawer-chevron svg {
            width:16px;
            height:16px;
        }
        .studio-review-drawer[open] > summary:hover .studio-review-drawer-chevron {
            background:#202a49;
            box-shadow:0 0 8px #657dff88, inset 0 0 6px #657dff44;
        }
        .studio-review-drawer[open] > summary:active .studio-review-drawer-chevron {
            transform:scale(.92);
        }
        @media (prefers-reduced-motion:reduce) {
            .studio-review-drawer[open] .studio-review-drawer-chevron {transition:none;}
        }
        .studio-review-drawer-handle {display:none;}
        .studio-review-drawer:not([open]) {padding:0!important;border-top:0!important;}
        .studio-review-drawer:not([open]) > summary {margin:0!important;justify-content:center;}
        .studio-review-drawer:not([open]) .studio-review-drawer-title,
        .studio-review-drawer:not([open]) .studio-review-drawer-chevron {display:none;}
        .studio-review-drawer:not([open]) .studio-review-drawer-handle {display:block;width:52px;text-align:center;border:1px solid #5368bc;border-radius:8px 8px 3px 3px;color:#c5d0ff;background:#171e32;font:18px/22px Georgia,serif;letter-spacing:-3px;padding-right:3px;animation:story-review-handle-pulse 2s ease-in-out infinite;}
        .st-key-story_nav_review:has(.studio-review-drawer:not([open])) {padding-bottom:0!important;}
        /* Allocate the remaining panel height to the tree, including when
           the native review drawer closes. Match keyed blocks and wrappers. */
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] > :is(.st-key-story_nav_layout, :has(.st-key-story_nav_layout)) {
            display:flex!important;flex-direction:column!important;
            flex:1 1 0%!important;min-height:0!important;height:0!important;
        }
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] {
            display:grid!important;grid-template-rows:minmax(0,1fr) auto!important;
            align-content:stretch!important;align-items:stretch!important;
            flex:1 1 0%!important;height:100%!important;min-height:0!important;
        }
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] > :is(.st-key-story_nav_tree, :has(.st-key-story_nav_tree)) {
            display:flex!important;flex-direction:column!important;
            height:100%!important;min-height:0!important;max-height:none!important;
        }
        .st-key-story_nav_tree {height:100%!important;max-height:none!important;}
        .st-key-story_nav_tree iframe {height:100%!important;max-height:none!important;}
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] > :is(.st-key-story_nav_review, :has(.st-key-story_nav_review)) {
            height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;
        }
        .st-key-story_nav_review:has(.studio-review-drawer:not([open])) :is([data-testid="stElementContainer"], [data-testid="stMarkdown"], [data-testid="stMarkdownContainer"]) {
            height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;
        }
        .st-key-story_nav_review .studio-review-drawer:not([open]) {
            height:auto!important;min-height:30px!important;max-height:none!important;overflow:visible!important;
        }
        .studio-review-drawer:not([open]) > summary {min-height:30px!important;overflow:visible!important;align-items:center!important;}
        /* Streamlit may put the key on the vertical block itself. Size
           the actual layout block, not only a nested vertical block. */
        .st-key-studio_story_structure[data-testid="stVerticalBlock"],
        .st-key-studio_story_structure > [data-testid="stVerticalBlock"] {
            display:flex!important;flex-direction:column!important;
            min-height:0!important;box-sizing:border-box!important;
        }
        .st-key-story_nav_layout,
        .st-key-studio_story_structure :is([data-testid="stVerticalBlock"],[data-testid="stVerticalBlockBorderWrapper"]):has(> .st-key-story_nav_layout):not(.st-key-studio_story_structure):not(:has(.studio-panel-heading)) {
            flex:1 1 0%!important;height:0!important;min-height:0!important;max-height:none!important;
        }
        .st-key-story_nav_layout[data-testid="stVerticalBlock"],
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] {
            display:flex!important;flex-direction:column!important;
            justify-content:flex-start!important;gap:8px!important;
        }
        .st-key-story_nav_layout > [data-testid="stVerticalBlock"] {height:100%!important;flex:1 1 0%!important;}
        .st-key-story_nav_tree,
        .st-key-story_nav_layout :is([data-testid="stVerticalBlock"],[data-testid="stVerticalBlockBorderWrapper"]):has(> .st-key-story_nav_tree) {
            flex:1 1 0%!important;height:0!important;min-height:0!important;max-height:none!important;
            display:flex!important;flex-direction:column!important;
        }
        .st-key-story_nav_tree :is([data-testid="stVerticalBlock"],[data-testid="stElementContainer"],[data-testid="stCustomComponentV1"],iframe) {
            flex:1 1 0%!important;height:100%!important;min-height:0!important;max-height:none!important;
        }
        .st-key-story_nav_review {flex:0 0 auto!important;height:auto!important;max-height:none!important;}
        .st-key-story_nav_review:has(.studio-review-drawer:not([open])) {min-height:34px!important;overflow:visible!important;}
        .st-key-story_nav_review .studio-review-drawer:not([open]) > summary {height:auto!important;max-height:none!important;min-height:30px!important;}
        /* The collapsed handle sits inside the lower panel border. */
        .st-key-studio_story_structure:has(.studio-review-drawer:not([open])) :is([data-testid="stVerticalBlock"], [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stElementContainer"], [data-testid="stMarkdown"], [data-testid="stMarkdownContainer"]):has(.studio-review-drawer:not([open])),
        .st-key-studio_story_structure:has(.studio-review-drawer:not([open])),
        .st-key-studio_story_structure:has(.studio-review-drawer:not([open])) > [data-testid="stVerticalBlock"],
        .st-key-story_nav_layout:has(.studio-review-drawer:not([open])),
        .st-key-story_nav_layout:has(.studio-review-drawer:not([open])) > [data-testid="stVerticalBlock"] {
            overflow:visible!important;
        }
        .studio-review-drawer:not([open]) .studio-review-drawer-handle {
            position:relative;
            z-index:5;
            transform:translateY(var(--review-tab-offset, 0px));
            box-sizing:border-box;
            width:72px;
            height:16px;
            padding:0;
            font:14px/14px Georgia,serif;
            letter-spacing:-2px;
            border:1px solid #5264E8;
            border-radius:7px 7px 0 0;
            background:#101725;
            color:#d6dfff;
            cursor:pointer;
            animation:studio-illustration-blue-pulse 1.9s ease-in-out infinite;
        }

        /* Shared Story Structure / Review Path palette. */
        .studio-review-cascade-node.depth-0 {--review-level-color:#C17B60;}
        .studio-review-cascade-node.depth-1 {--review-level-color:#D4B675;}
        .studio-review-cascade-node.depth-2 {--review-level-color:#86B391;}
        .studio-review-cascade-node:not(.is-target) .studio-review-cascade-icon,
        .studio-review-cascade-node:not(.is-target) .studio-review-cascade-type {
            color:var(--review-level-color,#DED6C6)!important;
        }
        .studio-review-cascade-node:not(:last-child)::after {
            border-color:var(--review-level-color,#DED6C6)!important;
            opacity:.65;
        }
        @media (prefers-reduced-motion:reduce) {.studio-review-drawer-handle {animation:none!important;}}
        </style>""", unsafe_allow_html=True)

        # Measure the actual panel rather than relying on percentage heights
        # through Streamlit's intermediate component wrappers.
        script = r"""
        <script>
        (() => {
            let doc;
            try { doc = window.parent.document; }
            catch (_) { doc = document; }
            const win = doc.defaultView;
            let attempts = 0;
            const initialize = () => {
            const panel = doc.querySelector('.st-key-studio_story_structure');
            const layout = panel?.querySelector('.st-key-story_nav_layout');
            const tree = layout?.querySelector('.st-key-story_nav_tree');
            const review = layout?.querySelector('.st-key-story_nav_review');
            const frame = tree?.querySelector('iframe');
            if (!panel || !layout || !tree || !review || !frame) {
                if (++attempts < 120) win.setTimeout(initialize, 50);
                return;
            }

            win.__fableNavSizingCleanup?.();
            let pending = 0;
            const set = (el, property, value) => {
                if (el.style.getPropertyValue(property) !== value ||
                    el.style.getPropertyPriority(property) !== 'important') {
                    el.style.setProperty(property, value, 'important');
                }
            };
            const size = (el, height) => {
                const px = Math.max(0, Math.floor(height)) + 'px';
                set(el, 'height', px);
                set(el, 'min-height', px);
                set(el, 'max-height', px);
                set(el, 'flex', '0 0 auto');
            };
            // Animate the measured review height so the navigation above it
            // receives the freed space continuously, not in a single jump.
            let reviewStyle = doc.getElementById('fable-review-motion-style');
            if (!reviewStyle) {
                reviewStyle = doc.createElement('style');
                reviewStyle.id = 'fable-review-motion-style';
                reviewStyle.textContent = `body .st-key-studio_story_structure .st-key-story_nav_review {
                    height: var(--fable-review-height, auto) !important;
                    box-sizing: border-box !important;
                }`;
                doc.head.append(reviewStyle);
            }
            const root = doc.documentElement;
            const motion = win.matchMedia('(prefers-reduced-motion: reduce)');
            const reviewState = win.__fableReviewMotion ||= {};
            let motionFrame = 0;
            let motionTarget = null;
            let transitionAnchor = null;
            let drawerTransition = null;
            let resizeQueued = 0;
            const naturalReviewHeight = () => {
                const previous = root.style.getPropertyValue('--fable-review-height');
                root.style.setProperty('--fable-review-height', 'auto');
                const height = review.getBoundingClientRect().height;
                if (previous) root.style.setProperty('--fable-review-height', previous);
                else root.style.removeProperty('--fable-review-height');
                return height;
            };
            const setReviewHeight = value => {
                root.style.setProperty('--fable-review-height', Math.max(0, value) + 'px');
                reviewState.height = value;
            };
            const animateReview = () => {
                resizeQueued = 0;
                if (!review.isConnected) return;
                const measured = drawerTransition?.target ?? naturalReviewHeight();
                const maximum = Math.max(34, panel.getBoundingClientRect().height - 75);
                const target = Math.min(measured, maximum);
                if (!Number.isFinite(target) || target <= 0) return;
                const start = review.getBoundingClientRect().height;
                if (motionFrame) win.cancelAnimationFrame(motionFrame);
                motionFrame = 0;
                motionTarget = target;
                if (motion.matches || Math.abs(target - start) < 1) {
                    setReviewHeight(target);
                    motionTarget = null;
                    transitionAnchor = null;
                    if (measured > maximum) set(review, 'overflow', 'auto');
                    else review.style.removeProperty('overflow');
                    schedule();
                    return;
                }
                const initial = win.performance.now();
                // Drawer clicks use a slower, soft start and finish. Changes
                // to the selected review path keep their existing timing.
                const drawerToggle = Boolean(transitionAnchor);
                const duration = drawerToggle ? 520 : 320;
                set(review, 'overflow', 'hidden');
                setReviewHeight(start);
                const tick = now => {
                    const progress = Math.max(0, Math.min(1, (now - initial) / duration));
                    const eased = drawerToggle
                        ? (1 - Math.cos(Math.PI * progress)) / 2
                        : 1 - Math.pow(1 - progress, 3);
                    setReviewHeight(start + (target - start) * eased);
                    sync();
                    if (progress < 1) motionFrame = win.requestAnimationFrame(tick);
                    else {
                        motionFrame = 0;
                        const completedDrawer = drawerTransition;
                        drawerTransition = null;
                        if (completedDrawer?.closing && completedDrawer.drawer.isConnected) {
                            completedDrawer.drawer.open = false;
                            completedDrawer.fade?.cancel();
                            const handle = completedDrawer.drawer.querySelector('.studio-review-drawer-handle');
                            handle?.animate([{opacity:0},{opacity:1}], {duration:220, easing:'ease-out'});
                        }
                        motionTarget = null;
                        transitionAnchor = null;
                        setReviewHeight(target);
                        if (measured > maximum) set(review, 'overflow', 'auto');
                        else review.style.removeProperty('overflow');
                        schedule();
                    }
                };
                motionFrame = win.requestAnimationFrame(tick);
            };
            const queueReview = () => {
                if (drawerTransition) return;
                win.clearTimeout(resizeQueued);
                resizeQueued = win.setTimeout(animateReview, 110);
            };
            const sync = () => {
                pending = 0;
                if (!panel.isConnected || !frame.isConnected) return;
                const style = win.getComputedStyle(panel);
                const bottom = panel.getBoundingClientRect().bottom
                    - (parseFloat(style.paddingBottom) || 0)
                    - (parseFloat(style.borderBottomWidth) || 0);
                const top = tree.getBoundingClientRect().top;
                const layoutTop = layout.getBoundingClientRect().top;
                const available = bottom - top;
                if (available <= 0) return;
                // Keep the existing spacing between the two sections.
                const gap = 8;
                const reviewHeight = review.getBoundingClientRect().height;
                const collapsed = review.querySelector('.studio-review-drawer:not([open])') || (drawerTransition?.closing ? drawerTransition.drawer : null);
                // The collapsed tab is positioned independently at the border.
                // Reserve only its visible height and a small clearance.
                const innerBottom = panel.getBoundingClientRect().bottom
                    - (parseFloat(style.borderBottomWidth) || 0);
                const tabHeight = collapsed?.querySelector('.studio-review-drawer-handle')?.offsetHeight || 16;
                let height = Math.max(40, collapsed
                    ? innerBottom - top - tabHeight - 10 - gap
                    : available - reviewHeight - gap - 4);
                if (transitionAnchor) {
                    const end = collapsed
                        ? innerBottom - top - tabHeight - 10 - gap
                        : available - (motionTarget ?? reviewHeight) - gap - 4;
                    const delta = (motionTarget ?? transitionAnchor.review) - transitionAnchor.review;
                    const progress = Math.abs(delta) < 1 ? 0 :
                        Math.max(0, Math.min(1, (reviewHeight - transitionAnchor.review) / delta));
                    height = Math.max(40, transitionAnchor.tree + (end - transitionAnchor.tree) * progress);
                }
                size(layout, (collapsed ? innerBottom : bottom) - layoutTop);
                for (let el = frame; el && el !== layout; el = el.parentElement) {
                    size(el, height);
                }
                const drawer = review.querySelector('.studio-review-drawer');
                const handle = drawer?.querySelector('.studio-review-drawer-handle');
                if (drawer && handle && !drawer.open) {
                    const summary = drawer.querySelector('summary');
                    const rect = summary.getBoundingClientRect();
                    const naturalTop = rect.top + (rect.height - handle.offsetHeight) / 2;
                    const offset = panel.getBoundingClientRect().bottom - (parseFloat(style.borderBottomWidth) || 1) - handle.offsetHeight - naturalTop;
                    set(handle, '--review-tab-offset', offset + 'px');
                }
            };
            const schedule = () => {
                if (!pending) pending = win.requestAnimationFrame(sync);
            };
            const toggle = event => {
                if (event.target.matches('.studio-review-drawer')) { if (!drawerTransition) queueReview(); schedule(); }
            };
            const freezeBeforeToggle = event => {
                const summary = event.target.closest('.studio-review-drawer > summary');
                if (!summary || motion.matches) return;
                const drawer = summary.parentElement;
                event.preventDefault();
                if (drawerTransition || motionFrame) return;
                win.clearTimeout(resizeQueued);
                resizeQueued = 0;
                const start = review.getBoundingClientRect().height;
                const closing = drawer.open;
                transitionAnchor = {review: start, tree: tree.getBoundingClientRect().height};
                setReviewHeight(start);
                set(review, 'overflow', 'hidden');
                if (closing) {
                    // Measure the closed height without painting the closed state.
                    drawer.open = false;
                    const target = naturalReviewHeight();
                    drawer.open = true;
                    drawerTransition = {drawer, closing, target};
                    const content = drawer.querySelector('.studio-review-cascade-path');
                    if (content) drawerTransition.fade = content.animate([{opacity: 1}, {opacity: 0}], {
                        duration: 520, easing: 'ease-in-out', fill: 'forwards'
                    });
                } else {
                    // Keep the handle visible as the open content fades in.
                    const handle = drawer.querySelector('.studio-review-drawer-handle');
                    const rect = handle?.getBoundingClientRect();
                    let ghost;
                    if (handle && rect?.width) {
                        ghost = handle.cloneNode(true);
                        Object.assign(ghost.style, {position:'fixed', left:rect.left+'px', top:rect.top+'px',
                            width:rect.width+'px', height:rect.height+'px', zIndex:'100', pointerEvents:'none',
                            display:'block', boxSizing:'border-box', border:'1px solid #5264E8',
                            borderRadius:'7px 7px 0 0', background:'#101725', color:'#d6dfff',
                            textAlign:'center', transform:'none'});
                        doc.body.append(ghost);
                        ghost.animate([{opacity:1},{opacity:0}], {duration:220, easing:'ease-out'}).finished.then(() => ghost.remove(), () => ghost.remove());
                    }
                    drawer.open = true;
                    const target = naturalReviewHeight();
                    drawerTransition = {drawer, closing, target};
                    const content = drawer.querySelector('.studio-review-cascade-path');
                    if (content) content.animate([{opacity:0},{opacity:1}], {duration:480, easing:'ease-in-out'});
                }
                animateReview();
            };
            review.addEventListener('click', freezeBeforeToggle, true);
            review.addEventListener('toggle', toggle, true);
            const observer = new win.ResizeObserver(schedule);
            [panel, review, frame, tree].forEach(el => observer.observe(el));
            const drawer = review.querySelector('.studio-review-drawer');
            const drawerObserver = new win.ResizeObserver(queueReview);
            if (drawer) drawerObserver.observe(drawer);
            const contentObserver = new win.MutationObserver(queueReview);
            contentObserver.observe(review, {subtree:true, childList:true, characterData:true, attributes:true, attributeFilter:['open']});
            queueReview();
            // Streamlit can reset the iframe height after a render message.
            const frameObserver = new win.MutationObserver(schedule);
            frameObserver.observe(frame, {attributes:true, attributeFilter:['style','height']});
            win.addEventListener('resize', schedule);
            win.__fableNavSizingCleanup = () => {
                observer.disconnect();
                drawerObserver.disconnect();
                contentObserver.disconnect();
                if (motionFrame) win.cancelAnimationFrame(motionFrame);
                if (resizeQueued) win.clearTimeout(resizeQueued);
                frameObserver.disconnect();
                review.removeEventListener('toggle', toggle, true);
                review.removeEventListener('click', freezeBeforeToggle, true);
                win.removeEventListener('resize', schedule);
                if (pending) win.cancelAnimationFrame(pending);
            };
            schedule();
            };
            initialize();
        })();
        </script>
        """
        try:
            st.html(script, unsafe_allow_javascript=True)
        except TypeError:
            components.html(script, width=1, height=0, scrolling=False)
