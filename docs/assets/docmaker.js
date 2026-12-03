// docMaker theme: navigation as on most web sites.
// - The site title in the header leads to the home page, like the logo.
// - The side index is titled "Contents".
// - On narrower windows the index becomes a collapsible box above the title.
// - In the API, each class card opens with its description and is collapsible,
//   closed at first; a link to a class opens its card.
// - Every diagram and figure opens full screen from a button, with zoom and
//   panning; its links still work there.
document.addEventListener("DOMContentLoaded", function () {
  var logo = document.querySelector("a.md-header__button.md-logo");
  var title = document.querySelector(".md-header__title .md-header__topic");
  if (logo && title) {
    title.style.cursor = "pointer";
    title.addEventListener("click", function () { window.location.href = logo.href; });
  }

  // every diagram and figure has a button that opens it in the full-screen viewer
  document.querySelectorAll(".docmaker-picture, .md-typeset figure.dm-figure").forEach(function (frame) {
    var picture = frame.querySelector("svg, img");
    if (!picture) { return; }
    var button = document.createElement("button");
    button.type = "button";
    button.className = "dm-expand";
    button.title = "Open full screen";
    button.setAttribute("aria-label", "Open full screen");
    button.textContent = "⤢";
    button.addEventListener("click", function () { openViewer(picture); });
    frame.classList.add("dm-expandable");
    frame.appendChild(button);
  });

  // in the API, the attributes of a class are shown by their table only: the
  // entry of each attribute and its line in the index are removed, and the
  // names in the table are no longer links to those entries
  document.querySelectorAll(".md-typeset .doc-class .doc-attribute").forEach(function (entry) {
    entry.remove();
  });
  document.querySelectorAll(".md-sidebar--primary code.doc-symbol-attribute").forEach(function (symbol) {
    var line = symbol.closest("li");
    if (line) { line.remove(); }
  });
  document.querySelectorAll(".md-typeset .doc-class .doc-section-title").forEach(function (title) {
    if (title.textContent.trim() !== "Attributes:") { return; }
    var table = title.parentElement.nextElementSibling;
    if (!table) { return; }
    table.querySelectorAll("a").forEach(function (link) {
      link.replaceWith.apply(link, Array.prototype.slice.call(link.childNodes));
    });
  });

  // in the API, the table of the methods of a class holds everything about
  // them: the signature in the first column; the summary, then the other
  // sections of the docstring (Raises, Returns, ...) as short lines, in the
  // second. The entry of each method and its line in the index are removed.
  document.querySelectorAll(".md-typeset .doc-class .doc-section-title").forEach(function (title) {
    if (title.textContent.trim() !== "Methods:") { return; }
    var table = title.parentElement.nextElementSibling;
    if (!table) { return; }
    table.querySelectorAll("tbody tr").forEach(function (row) {
      var link = row.querySelector("td a[href^='#']");
      if (!link) { return; }
      var anchor = decodeURIComponent(link.getAttribute("href").slice(1));
      var heading = document.getElementById(anchor);
      var entry = heading && heading.closest(".doc-function");
      if (!entry) { return; }
      var signature = entry.querySelector(".doc-signature code");
      var code = document.createElement("code");
      code.textContent = signature ? signature.textContent.trim() : link.textContent.trim();
      link.replaceWith(code);
      var cell = row.children[row.children.length - 1];
      var contents = entry.querySelector(".doc-contents");
      if (contents && cell) { methodDetails(contents).forEach(function (line) { cell.appendChild(line); }); }
      entry.remove();
      document.querySelectorAll(".md-sidebar--primary a[href$='#" + CSS.escape(anchor) + "']").forEach(function (line) {
        var item = line.closest("li");
        if (item) { item.remove(); }
      });
    });
  });

  // in the API, a column of a table with no content in any row is not shown
  document.querySelectorAll(".md-typeset .doc-contents table").forEach(function (table) {
    var rows = table.querySelectorAll("tbody tr");
    var headers = table.querySelectorAll("thead th");
    headers.forEach(function (header, column) {
      var empty = Array.prototype.every.call(rows, function (row) {
        var cell = row.children[column];
        return !cell || cell.textContent.trim() === "";
      });
      if (!empty || rows.length === 0) { return; }
      header.style.display = "none";
      rows.forEach(function (row) { if (row.children[column]) { row.children[column].style.display = "none"; } });
    });
  });

  // in the API, each class card opens with its description, before the signature
  document.querySelectorAll(".md-typeset .doc-class").forEach(function (card) {
    var signature = card.querySelector(":scope > .doc-signature");
    var contents = card.querySelector(":scope > .doc-contents");
    if (!signature || !contents) { return; }
    var description = contents.querySelector(":scope > p:not(.doc-class-bases)");
    if (description) { card.insertBefore(description, signature); }

    // each class card is collapsible, closed at first: name and description stay visible
    var heading = card.querySelector(":scope > .doc-heading");
    if (!heading) { return; }
    card.classList.add("dm-class-collapsed");
    var arrow = document.createElement("button");
    arrow.type = "button";
    arrow.className = "dm-class-toggle";
    arrow.setAttribute("aria-label", "Open or close");
    arrow.addEventListener("click", function () { card.classList.toggle("dm-class-collapsed"); });
    heading.appendChild(arrow);
  });

  // a link to a class (from a class diagram or the index) opens its card
  function openTarget() {
    if (!window.location.hash) { return; }
    var target = document.getElementById(decodeURIComponent(window.location.hash.slice(1)));
    var card = target && target.closest(".doc-class");
    if (card) { card.classList.remove("dm-class-collapsed"); }
  }
  openTarget();
  window.addEventListener("hashchange", openTarget);

  // the side index is titled "Contents", whatever the tab
  var heading = document.querySelector(
    ".md-sidebar--primary .md-nav--lifted > .md-nav__list > .md-nav__item--active > .md-nav__link .md-ellipsis"
  );
  if (heading) { heading.textContent = "Contents"; }

  // in the side index, every sub-section starts closed
  document.querySelectorAll(
    ".md-sidebar--primary .md-nav__item--active > nav .md-nav__item--nested > input.md-nav__toggle"
  ).forEach(function (toggle) { toggle.checked = false; });

  // in the side index, a page with sections under it (and each of those
  // sections) gets an arrow to open them, closed at first
  document.querySelectorAll(".md-sidebar--primary li.md-nav__item").forEach(function (entry) {
    if (entry.classList.contains("md-nav__item--nested")) { return; }
    var link = entry.querySelector(":scope > a.md-nav__link");
    var children = entry.querySelector(":scope > nav.md-nav");
    if (!link || !children || !children.querySelector("a")) { return; }
    entry.classList.add("dm-collapsed");
    var arrow = document.createElement("button");
    arrow.type = "button";
    arrow.className = "dm-toggle";
    arrow.setAttribute("aria-label", "Open or close");
    arrow.addEventListener("click", function () { entry.classList.toggle("dm-collapsed"); });
    entry.insertBefore(arrow, link);
  });

  // narrower windows: the index of the tab as a collapsible box above the title
  var section = document.querySelector(
    ".md-sidebar--primary .md-nav--lifted > .md-nav__list > .md-nav__item--active > nav"
  );
  var pageTitle = document.querySelector(".md-content article h1");
  var sidebar = document.querySelector(".md-sidebar--primary");
  // a page that hides its side index (the home page) gets no compact index either
  if (section && pageTitle && sidebar && !sidebar.hidden) {
    var box = document.createElement("details");
    box.className = "dm-index-compact";
    var summary = document.createElement("summary");
    summary.textContent = "Contents";
    box.appendChild(summary);
    var list = compactList(section.querySelector(":scope > ul"));
    box.appendChild(list);
    pageTitle.insertAdjacentElement("beforebegin", box);
  }
});

// The entries of a list of the side index, copied as plain links. Every entry
// with entries under it (a sub-section such as Packages, or a page with its
// sections) is collapsible, and closed until the reader opens it.
function compactList(source) {
  var list = document.createElement("ul");
  source.querySelectorAll(":scope > li").forEach(function (entry) {
    var item = document.createElement("li");
    var title;
    var children;
    if (entry.classList.contains("md-nav__item--nested")) {
      var label = entry.querySelector(":scope > label.md-nav__link");
      children = entry.querySelector(":scope > nav > ul");
      if (!label || !children) { return; }
      title = document.createElement("span");
      title.textContent = label.textContent.trim();
    } else {
      var link = entry.querySelector(":scope > a.md-nav__link[href]");
      if (!link) { return; }
      title = document.createElement("a");
      title.href = link.href;
      title.textContent = link.textContent.trim();
      if (link.classList.contains("md-nav__link--active")) { title.className = "dm-current"; }
      children = entry.querySelector(":scope > nav.md-nav--secondary > ul");
    }
    if (children && children.children.length > 0) {
      var group = document.createElement("details");
      group.className = "dm-index-section";
      var summary = document.createElement("summary");
      summary.appendChild(title);
      group.appendChild(summary);
      group.appendChild(compactList(children));
      item.appendChild(group);
    } else {
      item.appendChild(title);
    }
    list.appendChild(item);
  });
  return list;
}

// The sections of a method docstring after its summary, as short lines for the
// table of the methods: "Raises ValueError: if ...", "Args season (str): ...".
function methodDetails(contents) {
  var lines = [];
  var children = Array.prototype.slice.call(contents.children);
  children.forEach(function (element, index) {
    if (index === 0 && element.tagName === "P") { return; }
    var sectionTitle = element.querySelector && element.querySelector(".doc-section-title");
    if (sectionTitle) {
      var name = sectionTitle.textContent.trim().replace(/:$/, "");
      var table = children[index + 1];
      if (!table || !table.querySelector || !table.querySelector("table")) { return; }
      var headers = Array.prototype.map.call(table.querySelectorAll("thead th"), function (th) { return th.textContent.trim(); });
      table.querySelectorAll("tbody tr").forEach(function (row) {
        var cells = Array.prototype.map.call(row.children, function (td) { return td.textContent.trim(); });
        var line = document.createElement("div");
        line.className = "dm-method-detail";
        var label = document.createElement("strong");
        label.textContent = name + " ";
        line.appendChild(label);
        var first = document.createElement("code");
        first.textContent = cells[0];
        line.appendChild(first);
        var typeColumn = headers.indexOf("Type");
        var rest = "";
        if (headers[0] === "Name" && typeColumn > 0 && cells[typeColumn]) { rest += " (" + cells[typeColumn] + ")"; }
        var descriptionColumn = headers.indexOf("Description");
        if (descriptionColumn >= 0 && cells[descriptionColumn]) { rest += ": " + cells[descriptionColumn]; }
        line.appendChild(document.createTextNode(rest));
        lines.push(line);
      });
      return;
    }
    if (element.tagName === "P" || element.tagName === "UL" || element.tagName === "OL") {
      var previous = children[index - 1];
      if (previous && previous.querySelector && previous.querySelector(".doc-section-title")) { return; }
      var extra = element.cloneNode(true);
      extra.classList.add("dm-method-detail");
      lines.push(extra);
    }
  });
  return lines;
}


// The full-screen viewer: a copy of the picture over the page. The wheel zooms
// around the pointer, dragging moves the picture, Esc or the close button
// leaves. A click without dragging follows the link under the pointer, as on
// the page.
function openViewer(picture) {
  var overlay = document.createElement("div");
  overlay.className = "dm-viewer";
  var stage = document.createElement("div");
  stage.className = "dm-viewer-stage";
  var copy = picture.cloneNode(true);
  var box = picture.getBoundingClientRect();
  var width = picture.tagName.toLowerCase() === "img" ? (picture.naturalWidth || box.width) : box.width;
  var height = picture.tagName.toLowerCase() === "img" ? (picture.naturalHeight || box.height) : box.height;
  copy.style.width = width + "px";
  copy.style.height = height + "px";
  copy.style.maxWidth = "none";
  stage.appendChild(copy);
  var close = document.createElement("button");
  close.type = "button";
  close.className = "dm-viewer-close";
  close.title = "Close";
  close.setAttribute("aria-label", "Close");
  close.textContent = "✕";
  var hint = document.createElement("div");
  hint.className = "dm-viewer-hint";
  hint.textContent = "Scroll to zoom · drag to move · Esc to close";
  overlay.appendChild(stage);
  overlay.appendChild(close);
  overlay.appendChild(hint);
  document.body.appendChild(overlay);
  document.body.style.overflow = "hidden";

  var scale = Math.min(window.innerWidth * 0.94 / width, window.innerHeight * 0.88 / height);
  var x = (window.innerWidth - width * scale) / 2;
  var y = (window.innerHeight - height * scale) / 2;
  function place() { stage.style.transform = "translate(" + x + "px, " + y + "px) scale(" + scale + ")"; }
  place();

  function leave() {
    overlay.remove();
    document.body.style.overflow = "";
    document.removeEventListener("keydown", onKey);
    window.removeEventListener("mousemove", onMove);
    window.removeEventListener("mouseup", onUp);
  }
  function onKey(event) { if (event.key === "Escape") { leave(); } }
  document.addEventListener("keydown", onKey);
  close.addEventListener("click", leave);

  overlay.addEventListener("wheel", function (event) {
    event.preventDefault();
    var factor = event.deltaY < 0 ? 1.15 : 1 / 1.15;
    var next = Math.min(Math.max(scale * factor, 0.1), 20);
    x = event.clientX - (event.clientX - x) * (next / scale);
    y = event.clientY - (event.clientY - y) * (next / scale);
    scale = next;
    place();
  }, { passive: false });

  var dragging = false;
  var moved = false;
  var startX = 0;
  var startY = 0;
  overlay.addEventListener("mousedown", function (event) {
    if (event.target === close) { return; }
    dragging = true;
    moved = false;
    startX = event.clientX;
    startY = event.clientY;
    overlay.classList.add("dm-viewer-dragging");
  });
  function onMove(event) {
    if (!dragging) { return; }
    var dx = event.clientX - startX;
    var dy = event.clientY - startY;
    if (Math.abs(dx) + Math.abs(dy) > 4) { moved = true; }
    x += dx;
    y += dy;
    startX = event.clientX;
    startY = event.clientY;
    place();
  }
  function onUp() {
    dragging = false;
    overlay.classList.remove("dm-viewer-dragging");
  }
  window.addEventListener("mousemove", onMove);
  window.addEventListener("mouseup", onUp);
  // a drag is not a click; a click on a link leaves the viewer and follows it
  stage.addEventListener("click", function (event) {
    if (moved) {
      event.preventDefault();
      event.stopPropagation();
      moved = false;
      return;
    }
    if (event.target.closest("a")) { leave(); }
  }, true);
}
