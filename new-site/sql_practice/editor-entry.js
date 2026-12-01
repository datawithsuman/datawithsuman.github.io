// Source of assets/sql-editor.js (bundled by: npx esbuild editor-entry.js --bundle --minify --format=esm --outfile=../assets/sql-editor.js)
import { basicSetup } from "codemirror";
import { EditorView, keymap } from "@codemirror/view";
import { Prec } from "@codemirror/state";
import { indentWithTab } from "@codemirror/commands";
import { sql, PostgreSQL } from "@codemirror/lang-sql";

export function createEditor({ parent, doc, schema, onChange, onRun, onSubmit }) {
  const view = new EditorView({
    doc,
    parent,
    extensions: [
      basicSetup,
      sql({ dialect: PostgreSQL, schema, upperCaseKeywords: true }),
      keymap.of([indentWithTab]),
      EditorView.lineWrapping,
      Prec.highest(keymap.of([
        { key: "Mod-Enter", run: () => { onRun(); return true; } },
        { key: "Mod-'", run: () => { onSubmit(); return true; } },
      ])),
      EditorView.updateListener.of((u) => { if (u.docChanged) onChange(u.state.doc.toString()); }),
      EditorView.contentAttributes.of({ "aria-label": "SQL editor" }),
      EditorView.theme({
        "&": { height: "100%", fontSize: "14px" },
        ".cm-scroller": { fontFamily: '"JetBrains Mono", ui-monospace, monospace', lineHeight: "1.6" },
        ".cm-gutters": { background: "#fff", border: "none", color: "#9AA3B2" },
        ".cm-activeLineGutter, .cm-activeLine": { background: "#F4F6F9" },
        "&.cm-focused": { outline: "none" },
      }),
    ],
  });
  return {
    get: () => view.state.doc.toString(),
    set: (t) => view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: t } }),
    focus: () => view.focus(),
  };
}
