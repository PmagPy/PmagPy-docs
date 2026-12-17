// Let [text](#name) links in the notebooks find headings by their Jupyter-style anchor.
//
// The notebooks link to sections as [aarm_magic](#aarm_magic) or
// [reading MagIC files](PmagPy_MagIC.ipynb#magic_read). Jupyter, GitHub and
// Jupyter Book 1 (myst_heading_anchors) slug a heading by lowercasing it,
// turning spaces into hyphens and dropping punctuation other than "-" and "_",
// so the heading "aarm_magic" is reached at #aarm_magic. MyST instead slugs it
// to "aarm-magic", and those links no longer resolve.
//
// This transform gives each notebook heading whose Jupyter-style slug differs
// from MyST's a label equal to that slug. The page's HTML id (#aarm-magic) is
// unchanged, so links into the site from before the upgrade still work.

function jupyterSlug(text) {
  return text
    .trim()
    .toLowerCase()
    .replace(/ /g, '-')
    .replace(/[^\p{L}\p{N}_\- ]/gu, '');
}

function headingText(node) {
  if (typeof node.value === 'string') return node.value;
  return (node.children ?? []).map(headingText).join('');
}

function visitHeadings(node, callback) {
  if (node.type === 'heading') callback(node);
  (node.children ?? []).forEach((child) => visitHeadings(child, callback));
}

const notebookHeadingAnchors = {
  name: 'Jupyter-style heading anchors in notebooks',
  stage: 'document',
  plugin: () => (tree, vfile) => {
    if (!vfile.path?.endsWith('.ipynb')) return;
    visitHeadings(tree, (heading) => {
      // Only implicit (unlabelled) headings; an explicit (label)= is left alone.
      if (heading.label && !heading.implicit) return;
      const slug = jupyterSlug(headingText(heading));
      if (!slug || slug === heading.identifier) return;
      heading.label = slug;
      heading.identifier = slug;
    });
  },
};

const plugin = {
  name: 'PmagPy docs',
  transforms: [notebookHeadingAnchors],
};

export default plugin;
