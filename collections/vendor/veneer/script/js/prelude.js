// The page runtime's JavaScript half (package js_runtime), evaluated once per
// page as "<prelude>" before any page script. It receives `host` — flat
// functions written in Dado (host.dado) over dom/, the diagnostics list and
// the timer heap — keeps it in this closure (page scripts never see it), and
// builds the DOM subset on top. It answers the object the Dado side drives
// the page through (listeners, timers, frames, DOM failures).
//
// THE SUBSET TABLE below is the one place the DOM subset's members are
// listed. The prelude checks at install that every interface's prototype
// has exactly the members the table lists (a drift fails the install), and
// the out tables drive JS0301. SCRIPTING.md is written from this table.
//
// No backslash appears in this file: it is embedded in a Dado triple-quoted
// literal by gen_prelude.py; a newline is String.fromCharCode(10).
(function (host, pagePath, pageHash) {
  'use strict';
  const NL = String.fromCharCode(10);
  const PRELUDE = '<prelude>';

  // ── THE SUBSET TABLE ────────────────────────────────────────────────────
  // in: v1 (SCRIPTING.md v1), v2 (SCRIPTING.md v2, built now because dom/
  // has them), v3 (SCRIPTING.md v3, layout queries: each forces the host's
  // style and layout up to date first), forms (FORMS.md "Scripting: DOM
  // additions": form controls, focus, input events), editing (FORMS.md
  // "contenteditable": the selection, Range, execCommand, innerText), mouse
  // (SCRIPTING.md "Pointer input and parsing HTML": MouseEvent/PointerEvent/
  // WheelEvent fields, pointer capture, innerHTML/outerHTML setters,
  // insertAdjacentHTML), extra (trivial over dom/, not yet in SCRIPTING.md).
  // out: known members that are out, each with why (JS0301 when touched).
  const NET = 'network and storage APIs are out by design (Veneer loads nothing)';
  const DIALOG = 'modal dialogs and new windows are out by design';
  const NAV = 'navigation is out by design: location is read-only';
  const WORKERS = 'workers are out by design';
  const WRITE = 'document.write is out by design (the document is parsed before scripts run)';
  const HITTEST = 'hit-testing from script is out of the DOM subset for now';
  const OBSERVERS = 'layout observers are out of the DOM subset for now; read the layout queries in a requestAnimationFrame callback';
  const SCREEN = 'the screen and device pixels are out of the DOM subset (layout is in CSS px)';
  const PARSE = 'createContextualFragment is out of the DOM subset: set innerHTML or call insertAdjacentHTML';
  const INPUT = 'drag and drop is out of the DOM subset for now';
  const DESIGN = 'designMode is out of the DOM subset: put contenteditable on the element to edit (FORMS.md)';
  const LATER = 'out of the DOM subset for now (SCRIPTING.md)';
  const ANIM = 'the Web Animations API is out of the DOM subset (CSS animations and transitions are in; their events are AnimationEvent and TransitionEvent)';
  const SHADOW = 'shadow DOM is out of the DOM subset';
  const FORMS = 'out of the form controls of the DOM subset (FORMS.md, "Scripting: DOM additions")';
  const POINTER = 'pen and touch input are out of the DOM subset (Veneer has one pointer, the mouse): tilt, twist, tangential pressure and coalesced or predicted events are not given';
  const LEGACYWHEEL = 'wheelDelta is legacy: read deltaX/deltaY (and deltaMode)';
  const LEGACYKEY = 'keyCode, charCode and which are legacy: read event.key (and event.code)';
  const CANVAS_LATER = 'out of the canvas 2D context of the DOM subset for now (SCRIPTING.md, "Canvas")';
  // CanvasPath: the path verbs CanvasRenderingContext2D and Path2D share.
  const PATH_MEMBERS = ['closePath', 'moveTo', 'lineTo', 'quadraticCurveTo', 'bezierCurveTo', 'arcTo', 'rect', 'roundRect', 'arc', 'ellipse'];
  const SELECTION = 'getTargetRanges is out of the DOM subset: read the selection (getSelection()) in beforeinput';

  // Members shared by several form interfaces (FORMS.md).
  const VALIDATION_MEMBERS = ['willValidate', 'validity', 'validationMessage', 'checkValidity', 'reportValidity', 'setCustomValidity'];
  const SELECTION_MEMBERS = ['select', 'selectionStart', 'selectionEnd', 'selectionDirection', 'setSelectionRange', 'setRangeText'];
  const FORM_ACTION_MEMBERS = ['formAction', 'formMethod', 'formEnctype', 'formTarget', 'formNoValidate'];

  const SUBSET = {
    EventTarget: {
      v1: ['addEventListener', 'removeEventListener', 'dispatchEvent'],
      v2: [], extra: [],
      out: {},
    },
    Event: {
      v1: ['type', 'bubbles', 'cancelable', 'defaultPrevented', 'target', 'currentTarget', 'timeStamp', 'preventDefault', 'stopPropagation', 'stopImmediatePropagation'],
      v2: [], extra: ['eventPhase', 'isTrusted'],
      out: { composedPath: LATER, composed: LATER, cancelBubble: LATER, returnValue: LATER, srcElement: LATER, initEvent: LATER },
    },
    UIEvent: {
      forms: ['view'],
      mouse: ['detail'],
      out: { which: LEGACYKEY, sourceCapabilities: LATER, initUIEvent: LATER },
    },
    KeyboardEvent: {
      forms: ['key', 'code', 'ctrlKey', 'shiftKey', 'altKey', 'metaKey', 'repeat', 'location', 'isComposing', 'getModifierState'],
      out: { keyCode: LEGACYKEY, charCode: LEGACYKEY, initKeyboardEvent: LATER },
    },
    MouseEvent: {
      forms: ['ctrlKey', 'shiftKey', 'altKey', 'metaKey', 'getModifierState'],
      mouse: ['clientX', 'clientY', 'pageX', 'pageY', 'screenX', 'screenY', 'offsetX', 'offsetY', 'x', 'y', 'movementX', 'movementY',
        'button', 'buttons', 'relatedTarget'],
      out: { initMouseEvent: LATER, layerX: LATER, layerY: LATER, fromElement: LATER, toElement: LATER },
    },
    PointerEvent: {
      forms: ['pointerId', 'pointerType', 'isPrimary'],
      mouse: ['width', 'height', 'pressure'],
      out: { tangentialPressure: POINTER, tiltX: POINTER, tiltY: POINTER, twist: POINTER, altitudeAngle: POINTER, azimuthAngle: POINTER, getCoalescedEvents: POINTER, getPredictedEvents: POINTER },
    },
    WheelEvent: {
      mouse: ['deltaX', 'deltaY', 'deltaZ', 'deltaMode', 'DOM_DELTA_PIXEL', 'DOM_DELTA_LINE', 'DOM_DELTA_PAGE'],
      out: { wheelDelta: LEGACYWHEEL, wheelDeltaX: LEGACYWHEEL, wheelDeltaY: LEGACYWHEEL },
    },
    FocusEvent: {
      forms: [],
      out: { relatedTarget: LATER },
    },
    InputEvent: {
      forms: ['data', 'inputType', 'isComposing'],
      out: { dataTransfer: LATER, getTargetRanges: SELECTION },
    },
    SubmitEvent: {
      forms: ['submitter'],
      out: {},
    },
    // CSS Animations / Transitions events.
    AnimationEvent: {
      extra: ['animationName', 'elapsedTime', 'pseudoElement'],
      out: {},
    },
    TransitionEvent: {
      extra: ['propertyName', 'elapsedTime', 'pseudoElement'],
      out: {},
    },
    Node: {
      v1: ['nodeType', 'nodeName', 'parentNode', 'parentElement', 'textContent', 'appendChild', 'remove'],
      v2: ['childNodes', 'firstChild', 'lastChild', 'nextSibling', 'previousSibling', 'insertBefore'],
      extra: ['hasChildNodes', 'contains', 'isConnected', 'removeChild'],
      out: {
        cloneNode: LATER, isEqualNode: LATER, isSameNode: LATER, normalize: LATER, ownerDocument: LATER,
        baseURI: LATER, getRootNode: LATER, compareDocumentPosition: LATER, nodeValue: LATER,
        replaceChild: LATER, lookupPrefix: LATER, lookupNamespaceURI: LATER, isDefaultNamespace: LATER,
      },
    },
    Element: {
      v1: ['tagName', 'localName', 'id', 'className', 'getAttribute', 'setAttribute', 'removeAttribute', 'hasAttribute', 'toggleAttribute', 'classList', 'style', 'hidden', 'click'],
      v2: ['querySelector', 'querySelectorAll', 'matches', 'closest', 'children', 'firstElementChild', 'lastElementChild', 'nextElementSibling', 'previousElementSibling', 'replaceWith', 'append', 'prepend'],
      v3: ['getBoundingClientRect', 'getClientRects', 'offsetWidth', 'offsetHeight', 'offsetTop', 'offsetLeft', 'offsetParent',
        'clientWidth', 'clientHeight', 'clientTop', 'clientLeft', 'scrollWidth', 'scrollHeight', 'scrollTop', 'scrollLeft',
        'scrollTo', 'scroll', 'scrollBy', 'scrollIntoView', 'onscroll'],
      forms: ['focus', 'blur', 'tabIndex'],
      editing: ['isContentEditable', 'contentEditable', 'innerText', 'innerHTML'],
      mouse: ['outerHTML', 'insertAdjacentHTML', 'setPointerCapture', 'releasePointerCapture', 'hasPointerCapture'],
      extra: ['childElementCount', 'getElementsByTagName'],
      out: {
        insertAdjacentElement: LATER, insertAdjacentText: LATER,
        outerText: LATER, attachShadow: SHADOW, shadowRoot: SHADOW, animate: ANIM, getAnimations: ANIM,
        dataset: LATER, attributes: LATER, getAttributeNames: LATER,
        getElementsByClassName: LATER, before: LATER, after: LATER, replaceChildren: LATER, requestFullscreen: DIALOG,
        title: LATER, lang: LATER, dir: LATER,
        draggable: INPUT, href: LATER, src: LATER, onclick: LATER,
        oninput: LATER, onchange: LATER, onsubmit: LATER, onkeydown: LATER, onfocus: LATER, onblur: LATER,
      },
    },
    // Interface objects only (for instanceof): every HTML element's wrapper
    // is one, chosen by local name (FORMS.md).
    HTMLElement: { out: {} },
    HTMLFormElement: {
      forms: ['elements', 'length', 'name', 'action', 'method', 'enctype', 'target', 'noValidate', 'submit', 'requestSubmit', 'reset', 'checkValidity', 'reportValidity'],
      out: { acceptCharset: LATER, autocomplete: LATER, encoding: LATER, rel: LATER, relList: LATER },
    },
    HTMLInputElement: {
      forms: ['type', 'name', 'value', 'defaultValue', 'checked', 'defaultChecked', 'indeterminate', 'disabled', 'readOnly', 'required',
        'placeholder', 'maxLength', 'minLength', 'min', 'max', 'step', 'size', 'pattern', 'multiple', 'autofocus', 'form', 'labels',
        'valueAsNumber', 'stepUp', 'stepDown', 'alt', ...SELECTION_MEMBERS, ...VALIDATION_MEMBERS, ...FORM_ACTION_MEMBERS],
      out: {
        files: FORMS, valueAsDate: FORMS, showPicker: FORMS, list: FORMS, webkitdirectory: FORMS, webkitEntries: FORMS,
        accept: FORMS, capture: FORMS, autocomplete: LATER, dirName: LATER, inputMode: LATER, height: LATER, width: LATER, src: LATER,
        popoverTargetElement: LATER, popoverTargetAction: LATER,
      },
    },
    HTMLTextAreaElement: {
      forms: ['type', 'name', 'value', 'defaultValue', 'textLength', 'rows', 'cols', 'wrap', 'disabled', 'readOnly', 'required',
        'placeholder', 'maxLength', 'minLength', 'autofocus', 'form', 'labels', ...SELECTION_MEMBERS, ...VALIDATION_MEMBERS],
      out: { autocomplete: LATER, dirName: LATER, inputMode: LATER },
    },
    HTMLSelectElement: {
      forms: ['type', 'name', 'value', 'multiple', 'size', 'disabled', 'required', 'autofocus', 'form', 'labels', 'options',
        'selectedOptions', 'selectedIndex', 'length', 'item', 'namedItem', 'add', 'remove', ...VALIDATION_MEMBERS],
      out: { showPicker: FORMS, autocomplete: LATER },
    },
    HTMLOptionElement: {
      forms: ['value', 'text', 'label', 'selected', 'defaultSelected', 'disabled', 'index', 'form'],
      out: {},
    },
    HTMLOptGroupElement: { forms: ['label', 'disabled'], out: {} },
    HTMLButtonElement: {
      forms: ['type', 'name', 'value', 'disabled', 'autofocus', 'form', 'labels', ...FORM_ACTION_MEMBERS, ...VALIDATION_MEMBERS],
      out: { popoverTargetElement: LATER, popoverTargetAction: LATER, command: LATER, commandForElement: LATER },
    },
    HTMLLabelElement: { forms: ['htmlFor', 'control', 'form'], out: {} },
    HTMLFieldSetElement: { forms: ['disabled', 'name', 'form', 'elements', 'type', ...VALIDATION_MEMBERS], out: {} },
    HTMLLegendElement: { forms: ['form'], out: {} },
    HTMLOutputElement: { forms: ['value', 'defaultValue', 'htmlFor', 'name', 'form', 'labels', 'type', ...VALIDATION_MEMBERS], out: {} },
    HTMLProgressElement: { forms: ['value', 'max', 'position', 'labels'], out: {} },
    HTMLMeterElement: { forms: ['value', 'min', 'max', 'low', 'high', 'optimum', 'labels'], out: {} },
    // Collections are array snapshots (SCRIPTING.md): `length`, index access
    // and iteration are the array's; the members below are added.
    HTMLCollection: { forms: ['item', 'namedItem'], out: {} },
    HTMLFormControlsCollection: { forms: ['namedItem'], out: {} },
    HTMLOptionsCollection: { forms: ['selectedIndex'], out: { add: LATER, remove: LATER } },
    RadioNodeList: { forms: ['value', 'item'], out: {} },
    ValidityState: {
      forms: ['valueMissing', 'typeMismatch', 'patternMismatch', 'tooLong', 'tooShort', 'rangeUnderflow', 'rangeOverflow', 'stepMismatch', 'badInput', 'customError', 'valid'],
      out: {},
    },
    FormData: {
      forms: ['append', 'delete', 'get', 'getAll', 'has', 'set', 'entries', 'keys', 'values', 'forEach'],
      out: {},
    },
    // <canvas> (SCRIPTING.md "Canvas"): the 2D context and its objects.
    HTMLCanvasElement: { canvas: ['width', 'height', 'getContext', 'toDataURL', 'toBlob'], out: { captureStream: LATER, transferControlToOffscreen: LATER } },
    CanvasRenderingContext2D: {
      canvas: ['canvas', 'getContextAttributes', 'save', 'restore', 'reset', 'scale', 'rotate', 'translate', 'transform', 'setTransform',
        'getTransform', 'resetTransform', 'globalAlpha', 'globalCompositeOperation', 'imageSmoothingEnabled', 'imageSmoothingQuality',
        'fillStyle', 'strokeStyle', 'createLinearGradient', 'createRadialGradient', 'createConicGradient', 'createPattern',
        'shadowOffsetX', 'shadowOffsetY', 'shadowBlur', 'shadowColor', 'clearRect', 'fillRect', 'strokeRect', 'beginPath', 'fill',
        'stroke', 'clip', 'isPointInPath', 'isPointInStroke', 'fillText', 'strokeText', 'measureText', 'drawImage', 'createImageData',
        'getImageData', 'putImageData', 'lineWidth', 'lineCap', 'lineJoin', 'miterLimit', 'setLineDash', 'getLineDash', 'lineDashOffset',
        'font', 'textAlign', 'textBaseline', 'direction', ...PATH_MEMBERS],
      out: {
        filter: CANVAS_LATER, letterSpacing: CANVAS_LATER, wordSpacing: CANVAS_LATER, fontKerning: CANVAS_LATER, fontStretch: CANVAS_LATER,
        fontVariantCaps: CANVAS_LATER, textRendering: CANVAS_LATER, drawFocusIfNeeded: CANVAS_LATER, scrollPathIntoView: CANVAS_LATER,
        isContextLost: CANVAS_LATER, lang: CANVAS_LATER,
      },
    },
    CanvasGradient: { canvas: ['addColorStop'], out: {} },
    CanvasPattern: { canvas: ['setTransform'], out: {} },
    Path2D: { canvas: ['addPath', ...PATH_MEMBERS], out: {} },
    ImageData: { canvas: ['width', 'height', 'data', 'colorSpace'], out: {} },
    TextMetrics: {
      canvas: ['width', 'actualBoundingBoxLeft', 'actualBoundingBoxRight', 'actualBoundingBoxAscent', 'actualBoundingBoxDescent',
        'fontBoundingBoxAscent', 'fontBoundingBoxDescent', 'hangingBaseline', 'alphabeticBaseline', 'ideographicBaseline'],
      out: { emHeightAscent: CANVAS_LATER, emHeightDescent: CANVAS_LATER },
    },
    DOMMatrix: {
      canvas: ['a', 'b', 'c', 'd', 'e', 'f', 'm11', 'm12', 'm21', 'm22', 'm41', 'm42', 'is2D', 'isIdentity', 'multiply', 'translate',
        'scale', 'inverse', 'toString', 'toJSON'],
      out: { rotate: CANVAS_LATER, skewX: CANVAS_LATER, skewY: CANVAS_LATER, transformPoint: CANVAS_LATER, multiplySelf: CANVAS_LATER, invertSelf: CANVAS_LATER, toFloat32Array: CANVAS_LATER, toFloat64Array: CANVAS_LATER },
    },
    Text: {
      v1: ['data'], v2: [], extra: [],
      out: { splitText: LATER, wholeText: LATER, length: LATER, appendData: LATER, insertData: LATER, deleteData: LATER, replaceData: LATER, substringData: LATER },
    },
    Document: {
      v1: ['readyState', 'documentElement', 'body', 'getElementById', 'getElementsByTagName', 'createElement', 'createTextNode'],
      v2: ['querySelector', 'querySelectorAll'], v3: ['onscroll', 'scrollingElement'],
      forms: ['activeElement', 'hasFocus', 'forms'],
      editing: ['getSelection', 'execCommand', 'queryCommandState', 'queryCommandEnabled', 'queryCommandSupported', 'createRange'],
      extra: ['head', 'location'],
      out: {
        write: WRITE, writeln: WRITE, open: WRITE, close: WRITE, cookie: NET, createDocumentFragment: LATER, createComment: LATER,
        createEvent: LATER, getElementsByClassName: LATER, getElementsByName: LATER, designMode: DESIGN,
        title: LATER, images: LATER, links: LATER, scripts: LATER, currentScript: LATER, defaultView: LATER,
        elementFromPoint: HITTEST, elementsFromPoint: HITTEST, fonts: LATER, visibilityState: LATER,
        referrer: NET, URL: LATER, domain: NET, characterSet: LATER, contentType: LATER, styleSheets: LATER,
        adoptNode: LATER, importNode: LATER, createTreeWalker: LATER, createNodeIterator: LATER, onload: LATER,
      },
    },
    Selection: {
      editing: ['anchorNode', 'anchorOffset', 'focusNode', 'focusOffset', 'isCollapsed', 'rangeCount', 'type', 'getRangeAt',
        'collapse', 'collapseToStart', 'collapseToEnd', 'extend', 'setBaseAndExtent', 'selectAllChildren', 'removeAllRanges',
        'addRange', 'containsNode', 'toString'],
      out: { removeRange: LATER, deleteFromDocument: LATER, modify: LATER, setPosition: LATER, empty: LATER, direction: LATER, getComposedRanges: LATER },
    },
    Range: {
      editing: ['startContainer', 'startOffset', 'endContainer', 'endOffset', 'collapsed', 'commonAncestorContainer',
        'setStart', 'setEnd', 'setStartBefore', 'setStartAfter', 'setEndBefore', 'setEndAfter', 'collapse', 'selectNode',
        'selectNodeContents', 'cloneRange', 'toString'],
      out: {
        getBoundingClientRect: LATER, getClientRects: LATER, deleteContents: LATER, extractContents: LATER, cloneContents: LATER,
        insertNode: LATER, surroundContents: LATER, compareBoundaryPoints: LATER, comparePoint: LATER, isPointInRange: LATER,
        intersectsNode: LATER, createContextualFragment: PARSE, detach: LATER,
      },
    },
    DOMTokenList: {
      v1: ['add', 'remove', 'toggle', 'contains', 'replace', 'value', 'length', 'item'],
      v2: [], extra: ['toString'],
      out: { forEach: LATER, entries: LATER, keys: LATER, values: LATER, supports: LATER },
    },
    DOMRect: {
      v1: [], v2: [], v3: ['x', 'y', 'width', 'height', 'top', 'right', 'bottom', 'left', 'toJSON'], extra: [],
      out: {},
    },
    CSSStyleDeclaration: {
      v1: ['setProperty', 'getPropertyValue', 'removeProperty', 'cssText'],
      v2: [], extra: ['getPropertyPriority', 'length', 'item'],
      out: { parentRule: LATER },
    },
    Location: {
      v1: ['href', 'pathname', 'hash', 'search', 'host'],
      v2: [], extra: ['toString'],
      out: { assign: NAV, replace: NAV, reload: NAV, hostname: LATER, origin: LATER, protocol: LATER, port: LATER, ancestorOrigins: LATER },
    },
    Console: {
      v1: ['log', 'info', 'debug', 'warn', 'error', 'assert'],
      v2: [], extra: [],
      out: { table: LATER, group: LATER, groupCollapsed: LATER, groupEnd: LATER, time: LATER, timeEnd: LATER, timeLog: LATER, count: LATER, countReset: LATER, trace: LATER, dir: LATER, dirxml: LATER, clear: LATER },
    },
  };
  const GLOBALS = {
    v1: ['window', 'self', 'document', 'console', 'setTimeout', 'setInterval', 'clearTimeout', 'clearInterval', 'queueMicrotask', 'requestAnimationFrame', 'cancelAnimationFrame', 'performance', 'reportError', 'location'],
    v3: ['getComputedStyle', 'innerWidth', 'innerHeight', 'scrollX', 'scrollY', 'pageXOffset', 'pageYOffset', 'scrollTo', 'scroll', 'scrollBy', 'onscroll'],
    // The form interfaces (FORMS.md), `new Option()`.
    forms: ['UIEvent', 'KeyboardEvent', 'MouseEvent', 'PointerEvent', 'FocusEvent', 'InputEvent', 'SubmitEvent',
      'HTMLElement', 'HTMLFormElement', 'HTMLInputElement', 'HTMLTextAreaElement', 'HTMLSelectElement', 'HTMLOptionElement',
      'HTMLOptGroupElement', 'HTMLButtonElement', 'HTMLLabelElement', 'HTMLFieldSetElement', 'HTMLLegendElement',
      'HTMLOutputElement', 'HTMLProgressElement', 'HTMLMeterElement', 'HTMLCollection', 'HTMLFormControlsCollection',
      'HTMLOptionsCollection', 'RadioNodeList', 'ValidityState', 'FormData', 'Option'],
    // Pointer input (SCRIPTING.md).
    mouse: ['WheelEvent'],
    // <canvas> (SCRIPTING.md "Canvas").
    canvas: ['HTMLCanvasElement', 'CanvasRenderingContext2D', 'CanvasGradient', 'CanvasPattern', 'Path2D', 'ImageData', 'TextMetrics', 'DOMMatrix', 'devicePixelRatio'],
    // The selection (FORMS.md "contenteditable").
    editing: ['getSelection', 'Selection', 'Range'],
    // The interface objects (for instanceof), and DOMException.
    extra: ['EventTarget', 'Event', 'Node', 'Element', 'Text', 'Document', 'DOMTokenList', 'CSSStyleDeclaration', 'DOMRect', 'Location', 'Window', 'DOMException', 'AnimationEvent', 'TransitionEvent'],
    out: {
      fetch: NET, XMLHttpRequest: NET, WebSocket: NET, EventSource: NET, localStorage: NET, sessionStorage: NET,
      indexedDB: NET, caches: NET, Worker: WORKERS, SharedWorker: WORKERS, ServiceWorker: WORKERS,
      alert: DIALOG, confirm: DIALOG, prompt: DIALOG, open: DIALOG, print: DIALOG, history: NAV,
      navigator: 'the navigator (sendBeacon, serviceWorker, userAgent) is out of the DOM subset',
      matchMedia: 'matchMedia is v2 of the DOM subset (the style Environment answers it), not built yet',
      requestIdleCallback: LATER, cancelIdleCallback: LATER, MutationObserver: LATER, IntersectionObserver: OBSERVERS,
      ResizeObserver: OBSERVERS, CustomEvent: LATER, customElements: LATER, Image: LATER, Audio: LATER,
      Blob: NET, File: NET, FileReader: NET, AbortController: LATER, Notification: DIALOG,
      screen: SCREEN, outerWidth: SCREEN, outerHeight: SCREEN,
      postMessage: WORKERS, OffscreenCanvas: LATER, createImageBitmap: LATER, ImageBitmap: LATER, DOMPoint: LATER,
      DragEvent: INPUT, TouchEvent: POINTER, ClipboardEvent: FORMS, CompositionEvent: FORMS,
      HTMLAnchorElement: LATER, HTMLDivElement: LATER, HTMLImageElement: LATER, HTMLDataListElement: FORMS,
    },
  };

  // ── where: the page-script frame that called into the runtime ──────────
  function where(err) {
    let st = '';
    try { st = String((err || new Error()).stack || ''); } catch (e) { st = ''; }
    const lines = st.split(NL);
    for (let i = 0; i < lines.length; i++) {
      const t = lines[i].trim();
      if (!t.startsWith('at ')) continue;
      let p = t.slice(3);
      const o = p.lastIndexOf('(');
      if (o >= 0 && p.endsWith(')')) p = p.slice(o + 1, -1);
      const c2 = p.lastIndexOf(':');
      if (c2 < 0) continue;
      const c1 = p.lastIndexOf(':', c2 - 1);
      if (c1 < 0) continue;
      const file = p.slice(0, c1);
      if (file === PRELUDE) continue;
      const line = Number(p.slice(c1 + 1, c2)), col = Number(p.slice(c2 + 1));
      if (!(line > 0)) continue;
      return [file, line | 0, col | 0];
    }
    return ['', 0, 0];
  }

  function describe(e) {
    try { return String(e); } catch (x) { return 'an exception that cannot be converted to a string'; }
  }

  // HTML's "report the exception": a listener or callback threw where nothing
  // can catch it. JS0001 at the throwing place (or the caller, for a non-Error).
  function reportError(e) {
    const w = where(e instanceof Error ? e : null);
    let stack = '';
    try { stack = String((e && e.stack) || ''); } catch (x) { stack = ''; }
    host.report(describe(e), stack, w[0], w[1], w[2]);
  }

  // Out of the DOM subset: JS0301 once per member per page, at the caller;
  // the member reads as undefined, as in a browser that lacks it.
  const reported = new Set();
  function out(name, why) {
    if (reported.has(name)) return;
    reported.add(name);
    const w = where(null);
    host.outOfSubset(name, why, w[0], w[1], w[2]);
  }

  // ── DOMException, and DOM failures (dom/ codes 601–607) ─────────────────
  const LEGACY = { IndexSizeError: 1, HierarchyRequestError: 3, WrongDocumentError: 4, InvalidCharacterError: 5, NotFoundError: 8, NotSupportedError: 9, InvalidStateError: 11, SyntaxError: 12 };
  class DOMException extends Error {
    constructor(message, name) {
      super(message === undefined ? '' : String(message));
      Object.defineProperty(this, 'name', { value: name === undefined ? 'Error' : String(name), writable: true, configurable: true });
    }
    get code() { return LEGACY[this.name] || 0; }
  }
  // What a host function throws when a dom/ function failed with `code`.
  function domError(code, message) {
    let name = 'InvalidStateError';
    if (code === 602) name = 'NotFoundError';
    else if (code === 603) return new TypeError(message);
    else if (code === 604) name = message.includes('InvalidStateError') ? 'InvalidStateError' : message.includes('IndexSizeError') ? 'IndexSizeError' : message.includes('NoModificationAllowedError') ? 'NoModificationAllowedError' : 'OperationError';
    else if (code === 608) { if (message.includes('(TypeError)')) return new TypeError(message); name = 'InvalidStateError'; }
    else if (code === 605) name = message.includes('(SyntaxError)') ? 'SyntaxError' : 'InvalidCharacterError';
    else if (code === 606) name = message.includes('NotFoundError') ? 'NotFoundError' : message.includes('different documents') ? 'WrongDocumentError' : 'HierarchyRequestError';
    else if (code === 607) name = 'SyntaxError';
    return new DOMException(message, name);
  }

  // ── console → diagnostics (JS0101–JS0103) ───────────────────────────────
  function show(v) {
    if (typeof v === 'string') return v;
    if (v instanceof Error) return describe(v);
    if (v instanceof Node) {
      const t = v.nodeType;
      return t === 1 ? '<' + v.localName + '>' : v.nodeName;
    }
    if (v === globalThis) return '[object Window]';
    if (typeof v === 'function') return 'function ' + (v.name || '(anonymous)');
    if (typeof v === 'object' && v !== null) {
      try { const j = JSON.stringify(v); return j === undefined ? describe(v) : j; } catch (e) { return describe(v); }
    }
    return describe(v);
  }
  // console's format directives (%s %d %i %f %o %O %c %%) in a first string argument.
  function format(args) {
    if (args.length === 0) return '';
    if (typeof args[0] !== 'string' || !args[0].includes('%')) return args.map(show).join(' ');
    const f = args[0];
    let rest = 1, s = '';
    for (let i = 0; i < f.length; i++) {
      const c = f[i];
      if (c !== '%' || i + 1 >= f.length) { s += c; continue; }
      const d = f[i + 1];
      if (d === '%') { s += '%'; i++; continue; }
      if ('sdifoOc'.includes(d)) {
        i++;
        if (d === 'c') { rest++; continue; }
        if (rest >= args.length) { s += '%' + d; continue; }
        const a = args[rest++];
        if (d === 's') s += show(a);
        else if (d === 'd' || d === 'i') s += String(parseInt(a, 10));
        else if (d === 'f') s += String(parseFloat(a));
        else s += show(a);
        continue;
      }
      s += c;
    }
    for (; rest < args.length; rest++) s += ' ' + show(args[rest]);
    return s;
  }
  function logAt(level, args) {
    const w = where(null);
    host.log(level, format(args), w[0], w[1], w[2]);
  }
  class Console {
    log(...a) { logAt('log', a); }
    info(...a) { logAt('info', a); }
    debug(...a) { logAt('debug', a); }
    warn(...a) { logAt('warn', a); }
    error(...a) { logAt('error', a); }
    assert(cond, ...a) { if (!cond) logAt('error', ['Assertion failed' + (a.length ? ':' : ''), ...a]); }
  }
  const console = new Console();

  // ── node identity: one wrapper per dom.Node handle ──────────────────────
  const ID = Symbol('node');
  const WINDOW_ID = -1;
  const cache = new Map();
  function wrap(id) {
    if (!id) return null;
    if (id === WINDOW_ID) return globalThis;
    let w = cache.get(id);
    if (w) return w;
    const t = host.nodeType(id);
    const proto = t === 1 ? elementProto(id) : t === 3 ? Text.prototype : t === 9 ? Document.prototype : Node.prototype;
    w = Object.create(proto);
    Object.defineProperty(w, ID, { value: id });
    cache.set(id, w);
    return w;
  }
  function wrapAll(ids) { return ids.map(wrap); }
  // An element's interface: by local name for HTML elements (FORMS.md),
  // HTMLElement for the other HTML elements, Element otherwise.
  function elementProto(id) {
    if (!host.isHtml(id)) return Element.prototype;
    const c = HTML_INTERFACES[host.localName(id)];
    return (c || HTMLElement).prototype;
  }
  function idOf(n, what) {
    if (!(n instanceof Node)) throw new TypeError(what + ': the argument is not a Node');
    return n[ID];
  }
  function targetId(t) {
    const id = t == null ? undefined : t[ID];
    if (id === undefined) throw new TypeError('this EventTarget is not a node or the window');
    return id;
  }
  function illegal(name) {
    out('new ' + name + '()', 'only the document makes ' + name + ' objects in the DOM subset');
    throw new TypeError('Illegal constructor');
  }

  // ── events ──────────────────────────────────────────────────────────────
  // An Event is bound to a dom/ event (its id in EV) while it is dispatched:
  // its getters then read dom/; otherwise they read its own fields (F).
  const EV = Symbol('event'), F = Symbol('fields'), HOSTEV = Symbol('host event'), PASSIVE = Symbol('passive');
  const events = new Map();
  // An event's fields; the payload ones (key … submitter) are those of
  // dom's event record (dom/payload.dado), which never change while it is
  // dispatched, so a host event reads them once (`snapshot`).
  function fields(type, bubbles, cancelable) {
    return {
      type, bubbles, cancelable, prevented: false, target: null, time: host.now(), trusted: false, stop: false, stopImmediate: false,
      view: null, key: '', code: '', repeat: false, mods: 0, location: 0, mouse: false, inputType: '', data: null, submitter: null,
      animName: '', elapsed: 0, pseudo: '',
      pointerId: 0, pointerType: '', isPrimary: false,
      // MouseEvent/PointerEvent/WheelEvent (dom/mouse.dado). `whole`: the
      // coordinates read rounded down (a constructed MouseEvent; a host
      // event's come from dom already as a script reads them). `px`/`py`
      // null: page = client + the viewport's scroll, when read. `off`: the
      // offsetX/Y read while dispatched.
      detail: 0, iface: 0, whole: false, cx: 0, cy: 0, sx: 0, sy: 0, px: null, py: null, mx: 0, my: 0,
      button: 0, buttons: 0, related: null, width: 0, height: 0, pressure: 0, dx: 0, dy: 0, dz: 0, dmode: 0, off: null,
    };
  }
  // Modifier bits (dom.MOD_*).
  const MOD_SHIFT = 1, MOD_CTRL = 2, MOD_ALT = 4, MOD_META = 8;
  function initDict(init) { return init == null ? {} : Object(init); }
  function needType(n, name) { if (n < 1) throw new TypeError(name + ': the type argument is required'); }
  class Event {
    constructor(type, init) {
      needType(arguments.length, 'Event');
      const o = initDict(init);
      this[F] = fields(String(type), !!o.bubbles, !!o.cancelable);
      this[EV] = 0;
      this[PASSIVE] = false;
    }
    get type() { return this[EV] ? host.evGet(this[EV], 0) : this[F].type; }
    get target() { return this[EV] ? wrap(host.evGet(this[EV], 1)) : this[F].target; }
    get currentTarget() { return this[EV] ? wrap(host.evGet(this[EV], 2)) : null; }
    get eventPhase() { return this[EV] ? host.evGet(this[EV], 3) : 0; }
    get bubbles() { return this[EV] ? host.evGet(this[EV], 4) : this[F].bubbles; }
    get cancelable() { return this[EV] ? host.evGet(this[EV], 5) : this[F].cancelable; }
    get defaultPrevented() { return this[EV] ? host.evGet(this[EV], 6) : this[F].prevented; }
    get isTrusted() { return this[EV] ? host.evGet(this[EV], 7) : this[F].trusted; }
    get timeStamp() { return this[EV] ? host.evGet(this[EV], 8) : this[F].time; }
    preventDefault() {
      if (this[PASSIVE]) return;
      if (this[EV]) host.evAct(this[EV], 0); else if (this[F].cancelable) this[F].prevented = true;
    }
    stopPropagation() { if (this[EV]) host.evAct(this[EV], 1); else this[F].stop = true; }
    stopImmediatePropagation() { if (this[EV]) host.evAct(this[EV], 2); else { this[F].stop = true; this[F].stopImmediate = true; } }
  }

  // ── event interfaces with a payload (UI Events, Input Events, HTML) ─────
  // Constructed by a script: the fields come from the init dictionary and go
  // into dom's record when dispatched (so DadoScript listeners see them, and
  // a MouseEvent `click` runs activation behaviour, DOM §2.9). Made for a
  // host event: the fields are dom's record's.
  function modsOf(o) {
    return (o.shiftKey ? MOD_SHIFT : 0) | (o.ctrlKey ? MOD_CTRL : 0) | (o.altKey ? MOD_ALT : 0) | (o.metaKey ? MOD_META : 0);
  }
  const MODIFIER_KEYS = { Shift: MOD_SHIFT, Control: MOD_CTRL, Alt: MOD_ALT, Meta: MOD_META };
  function modifierState(e, k) { const b = MODIFIER_KEYS[String(k)]; return b ? (e[F].mods & b) !== 0 : false; }
  class UIEvent extends Event {
    constructor(type, init) {
      needType(arguments.length, 'UIEvent');
      super(type, init);
      const o = initDict(init);
      this[F].view = o.view == null ? null : o.view;
      this[F].detail = o.detail === undefined ? 0 : Number(o.detail) | 0;
    }
    get view() { return this[F].view; }
    get detail() { return this[F].detail; }
  }
  class KeyboardEvent extends UIEvent {
    constructor(type, init) {
      needType(arguments.length, 'KeyboardEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.key = o.key === undefined ? '' : String(o.key);
      f.code = o.code === undefined ? '' : String(o.code);
      f.repeat = !!o.repeat;
      f.location = Number(o.location) >>> 0;
      f.mods = modsOf(o);
    }
    get key() { return this[F].key; }
    get code() { return this[F].code; }
    get ctrlKey() { return (this[F].mods & MOD_CTRL) !== 0; }
    get shiftKey() { return (this[F].mods & MOD_SHIFT) !== 0; }
    get altKey() { return (this[F].mods & MOD_ALT) !== 0; }
    get metaKey() { return (this[F].mods & MOD_META) !== 0; }
    get repeat() { return this[F].repeat; }
    get location() { return this[F].location; }
    get isComposing() { return false; }
    getModifierState(k) { return modifierState(this, k); }
  }
  // A WebIDL `double` member of an init dictionary (TypeError when not finite).
  function dbl(o, k, dflt) {
    if (o[k] === undefined) return dflt;
    const v = Number(o[k]);
    if (!Number.isFinite(v)) throw new TypeError("Failed to read the '" + k + "' property: the provided double value is non-finite.");
    return v;
  }
  // What a coordinate reads as: whole px for MouseEvent and WheelEvent.
  function shownXY(f, v) { return f.whole ? Math.floor(v) : v; }
  // offsetX/Y: while dispatched, dom's (relative to the target's padding
  // edge); afterwards the same against the target it was dispatched to;
  // with no target, the page coordinates.
  function offsetOf(e) {
    const f = e[F];
    if (e[EV]) { const o = host.evOffset(e[EV]); if (o) { f.off = o; return o; } }
    if (f.off) return f.off;
    let ox = f.px !== null ? f.px : f.cx + viewportAt(2), oy = f.py !== null ? f.py : f.cy + viewportAt(3);
    const t = f.target;
    if (t instanceof Element) {
      const r = host.clientRects(t[ID]);
      if (r.length >= 4) {
        const m = host.boxMetrics(t[ID]);
        ox = f.cx - r[0] - m[6];
        oy = f.cy - r[1] - m[7];
      }
    }
    return f.whole ? [Math.round(ox), Math.round(oy)] : [ox, oy];
  }
  class MouseEvent extends UIEvent {
    constructor(type, init) {
      needType(arguments.length, 'MouseEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.mods = modsOf(o);
      f.mouse = true;
      f.iface = 1;
      f.whole = true;
      f.sx = dbl(o, 'screenX', 0); f.sy = dbl(o, 'screenY', 0);
      f.cx = dbl(o, 'clientX', 0); f.cy = dbl(o, 'clientY', 0);
      f.mx = dbl(o, 'movementX', 0); f.my = dbl(o, 'movementY', 0);
      f.button = o.button === undefined ? 0 : (Number(o.button) << 16) >> 16;
      f.buttons = o.buttons === undefined ? 0 : Number(o.buttons) & 0xffff;
      if (o.relatedTarget != null && !(o.relatedTarget instanceof EventTarget)) throw new TypeError("Failed to read the 'relatedTarget' property: it is not an EventTarget.");
      f.related = o.relatedTarget == null ? null : o.relatedTarget;
    }
    get ctrlKey() { return (this[F].mods & MOD_CTRL) !== 0; }
    get shiftKey() { return (this[F].mods & MOD_SHIFT) !== 0; }
    get altKey() { return (this[F].mods & MOD_ALT) !== 0; }
    get metaKey() { return (this[F].mods & MOD_META) !== 0; }
    getModifierState(k) { return modifierState(this, k); }
    get clientX() { const f = this[F]; return shownXY(f, f.cx); }
    get clientY() { const f = this[F]; return shownXY(f, f.cy); }
    get x() { return this.clientX; }
    get y() { return this.clientY; }
    get screenX() { const f = this[F]; return shownXY(f, f.sx); }
    get screenY() { const f = this[F]; return shownXY(f, f.sy); }
    get pageX() { const f = this[F]; return f.px !== null ? f.px : shownXY(f, f.cx + viewportAt(2)); }
    get pageY() { const f = this[F]; return f.py !== null ? f.py : shownXY(f, f.cy + viewportAt(3)); }
    get offsetX() { return offsetOf(this)[0]; }
    get offsetY() { return offsetOf(this)[1]; }
    get movementX() { return this[F].mx; }
    get movementY() { return this[F].my; }
    get button() { return this[F].button; }
    get buttons() { return this[F].buttons; }
    get relatedTarget() { return this[F].related; }
  }
  class PointerEvent extends MouseEvent {
    constructor(type, init) {
      needType(arguments.length, 'PointerEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.iface = 2;
      f.whole = false;
      f.pointerId = o.pointerId === undefined ? 0 : Number(o.pointerId) | 0;
      f.pointerType = o.pointerType === undefined ? '' : String(o.pointerType);
      f.isPrimary = !!o.isPrimary;
      f.width = dbl(o, 'width', 1); f.height = dbl(o, 'height', 1);
      f.pressure = o.pressure === undefined ? 0 : Math.fround(Number(o.pressure));
    }
    get pointerId() { return this[F].pointerId; }
    get pointerType() { return this[F].pointerType; }
    get isPrimary() { return this[F].isPrimary; }
    get width() { return this[F].width; }
    get height() { return this[F].height; }
    get pressure() { return this[F].pressure; }
  }
  class WheelEvent extends MouseEvent {
    constructor(type, init) {
      needType(arguments.length, 'WheelEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.iface = 3;
      f.dx = dbl(o, 'deltaX', 0); f.dy = dbl(o, 'deltaY', 0); f.dz = dbl(o, 'deltaZ', 0);
      f.dmode = o.deltaMode === undefined ? 0 : Number(o.deltaMode) >>> 0;
    }
    get deltaX() { return this[F].dx; }
    get deltaY() { return this[F].dy; }
    get deltaZ() { return this[F].dz; }
    get deltaMode() { return this[F].dmode; }
  }
  // WebIDL constants: on the interface object and its prototype.
  for (const [k, v] of [['DOM_DELTA_PIXEL', 0], ['DOM_DELTA_LINE', 1], ['DOM_DELTA_PAGE', 2]]) {
    Object.defineProperty(WheelEvent, k, { value: v, enumerable: true });
    Object.defineProperty(WheelEvent.prototype, k, { value: v, enumerable: true });
  }
  class FocusEvent extends UIEvent {
    constructor(type, init) { needType(arguments.length, 'FocusEvent'); super(type, init); }
  }
  class InputEvent extends UIEvent {
    constructor(type, init) {
      needType(arguments.length, 'InputEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.inputType = o.inputType === undefined ? '' : String(o.inputType);
      f.data = o.data == null ? null : String(o.data);
    }
    get data() { return this[F].data; }
    get inputType() { return this[F].inputType; }
    get isComposing() { return false; }
  }
  class SubmitEvent extends Event {
    constructor(type, init) {
      needType(arguments.length, 'SubmitEvent');
      super(type, init);
      const o = initDict(init);
      if (o.submitter != null && !(o.submitter instanceof HTMLElement)) throw new TypeError('SubmitEvent: submitter is not an HTMLElement');
      this[F].submitter = o.submitter == null ? null : o.submitter;
    }
    get submitter() { return this[F].submitter; }
  }
  class AnimationEvent extends Event {
    constructor(type, init) {
      needType(arguments.length, 'AnimationEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.animName = o.animationName === undefined ? '' : String(o.animationName);
      f.elapsed = o.elapsedTime === undefined ? 0 : Number(o.elapsedTime);
      f.pseudo = o.pseudoElement === undefined ? '' : String(o.pseudoElement);
    }
    get animationName() { return this[F].animName; }
    get elapsedTime() { return this[F].elapsed; }
    get pseudoElement() { return this[F].pseudo; }
  }
  class TransitionEvent extends Event {
    constructor(type, init) {
      needType(arguments.length, 'TransitionEvent');
      super(type, init);
      const o = initDict(init), f = this[F];
      f.animName = o.propertyName === undefined ? '' : String(o.propertyName);
      f.elapsed = o.elapsedTime === undefined ? 0 : Number(o.elapsedTime);
      f.pseudo = o.pseudoElement === undefined ? '' : String(o.pseudoElement);
    }
    get propertyName() { return this[F].animName; }
    get elapsedTime() { return this[F].elapsed; }
    get pseudoElement() { return this[F].pseudo; }
  }
  // Writes a constructed event's payload into dom's record `id`.
  function payloadToHost(ev, id) {
    const f = ev[F];
    if (ev instanceof KeyboardEvent) host.evSetUi(id, f.key, f.code, f.mods, f.repeat);
    else if (ev instanceof MouseEvent) {
      host.evSetUi(id, '', '', f.mods, false);
      host.evSetMouse(id, true);
      host.evInitMouse(id, f.iface, f.cx, f.cy, f.sx, f.sy, f.mx, f.my, f.button, f.buttons, f.related ? f.related[ID] : 0, f.detail);
      if (ev instanceof PointerEvent) host.evInitPointer(id, f.pointerId, f.pointerType, f.width, f.height, f.pressure, f.isPrimary);
      if (ev instanceof WheelEvent) host.evInitWheel(id, f.dx, f.dy, f.dz, f.dmode);
    }
    else if (ev instanceof InputEvent) host.evSetInput(id, f.inputType, f.data === null ? '' : f.data);
    else if (ev instanceof SubmitEvent) host.evSetSubmitter(id, f.submitter ? f.submitter[ID] : 0);
    else if (ev instanceof AnimationEvent || ev instanceof TransitionEvent) host.evSetAnim(id, f.animName, f.elapsed, f.pseudo);
  }
  // The interface of a host event (dom's interface, else the type and dom's
  // MouseEvent mark).
  const KEY_TYPES = new Set(['keydown', 'keyup', 'keypress']);
  const FOCUS_TYPES = new Set(['focus', 'blur', 'focusin', 'focusout']);
  const POINTER_TYPES = new Set(['click', 'auxclick', 'contextmenu', 'pointerdown', 'pointerup', 'pointermove', 'pointerover', 'pointerout', 'pointerenter', 'pointerleave', 'pointercancel']);
  function hostProto(type, mouse, iface) {
    if (iface === 3) return WheelEvent.prototype;
    if (iface === 2) return PointerEvent.prototype;
    if (iface === 1) return MouseEvent.prototype;
    if (KEY_TYPES.has(type)) return KeyboardEvent.prototype;
    if (mouse) return POINTER_TYPES.has(type) ? PointerEvent.prototype : MouseEvent.prototype;
    if (FOCUS_TYPES.has(type)) return FocusEvent.prototype;
    if (type === 'input' || type === 'beforeinput') return InputEvent.prototype;
    if (type === 'submit') return SubmitEvent.prototype;
    if (type.startsWith('animation')) return AnimationEvent.prototype;
    if (type.startsWith('transition')) return TransitionEvent.prototype;
    return Event.prototype;
  }
  // Keeps what a host event's getters answer after dom/ frees it.
  function snapshot(e, m) {
    const id = e[EV], f = e[F];
    f.type = host.evGet(id, 0); f.target = wrap(host.evGet(id, 1)); f.bubbles = host.evGet(id, 4);
    f.cancelable = host.evGet(id, 5); f.prevented = host.evGet(id, 6); f.trusted = host.evGet(id, 7); f.time = host.evGet(id, 8);
    // [key, code, repeat, mods, mouse, inputType, data, submitter]
    const p = host.evPayload(id);
    f.key = p[0]; f.code = p[1]; f.repeat = p[2]; f.mods = p[3]; f.mouse = p[4]; f.inputType = p[5];
    f.data = p[6] === '' ? null : p[6]; f.submitter = wrap(p[7]);
    if (f.type.startsWith('animation') || f.type.startsWith('transition')) {
      const a = host.evAnim(id);
      f.animName = a[0]; f.elapsed = a[1]; f.pseudo = a[2];
    }
    f.view = globalThis;
    // [iface, clientX, clientY, screenX, screenY, pageX, pageY, movementX,
    // movementY, button, buttons, detail, relatedTarget, pointerId,
    // pointerType, width, height, pressure, isPrimary, deltaX, deltaY,
    // deltaZ, deltaMode], as a script reads them (dom/mouse.dado).
    if (m && m[0]) {
      f.iface = m[0]; f.cx = m[1]; f.cy = m[2]; f.sx = m[3]; f.sy = m[4]; f.px = m[5]; f.py = m[6]; f.mx = m[7]; f.my = m[8];
      f.button = m[9]; f.buttons = m[10]; f.detail = m[11]; f.related = wrap(m[12]); f.pointerId = m[13]; f.pointerType = m[14];
      f.width = m[15]; f.height = m[16]; f.pressure = m[17]; f.isPrimary = m[18]; f.dx = m[19]; f.dy = m[20]; f.dz = m[21]; f.dmode = m[22];
      f.whole = false;
    } else if (f.mouse) { f.pointerId = 1; f.pointerType = 'mouse'; f.isPrimary = true; f.width = 1; f.height = 1; }
  }
  // The Event for dom/ event `id` (made for an event the host dispatched).
  function eventFor(id) {
    let e = events.get(id);
    if (e) return e;
    const m = host.evMouse(id);
    e = Object.create(hostProto(host.evGet(id, 0), host.evPayload(id)[4], m ? m[0] : 0));
    e[F] = fields('', false, false);
    e[EV] = id;
    e[HOSTEV] = true;
    e[PASSIVE] = false;
    snapshot(e, m);
    events.set(id, e);
    return e;
  }
  // At each task start: forget host events dom/ no longer has (their getters
  // answer the snapshot), and end JS events an interrupted dispatch left.
  function prune() {
    if (events.size === 0) return;
    for (const [id, e] of [...events]) {
      if (host.evGet(id, 10)) {
        if (host.evGet(id, 9)) continue;
        if (e[HOSTEV]) continue;
        e[F].prevented = host.evGet(id, 6);
        host.eventFree(id);
      }
      e[EV] = 0;
      events.delete(id);
    }
  }

  // Listener records, by key (the data the Dado trampoline passes back).
  const LIS = Symbol('listeners');
  const listeners = new Map();
  let nextKey = 1;
  function listOf(t) {
    let l = t[LIS];
    if (!l) { l = []; Object.defineProperty(t, LIS, { value: l }); }
    return l;
  }
  function flatten(options) {
    if (typeof options === 'boolean') return { capture: options, once: false, passive: false };
    if (options == null || (typeof options !== 'object' && typeof options !== 'function')) return { capture: false, once: false, passive: false };
    return { capture: !!options.capture, once: !!options.once, passive: !!options.passive };
  }
  const PASSIVE_TYPES = new Set(['wheel', 'mousewheel', 'touchstart', 'touchmove']);
  function drop(rec) {
    listeners.delete(rec.key);
    const l = rec.target[LIS];
    if (l) { const i = l.indexOf(rec); if (i >= 0) l.splice(i, 1); }
  }
  function internalListener(targetIdValue, type, fn) {
    const key = nextKey++;
    const rec = { key, target: null, type, fn, capture: true, once: false, passive: false, internal: true, id: 0 };
    rec.id = host.addListener(targetIdValue, type, true, false, key);
    listeners.set(key, rec);
  }

  class EventTarget {
    constructor() { illegal('EventTarget'); }
    addEventListener(type, fn, options) {
      const id = targetId(this);
      if (fn == null) return;
      if (typeof fn !== 'function' && typeof fn !== 'object') throw new TypeError('addEventListener: the listener is not an object');
      type = String(type);
      const o = flatten(options);
      // Chrome (and the DOM's "default passive value"): wheel and touch
      // listeners on the window, the document, its root element or the body
      // are passive unless they say otherwise.
      if (PASSIVE_TYPES.has(type) && !(options != null && typeof options === 'object' && options.passive !== undefined)
        && (id === WINDOW_ID || id === host.documentNode() || id === host.documentElement() || id === host.body())) o.passive = true;
      const list = listOf(this);
      if (list.some(r => r.type === type && r.fn === fn && r.capture === o.capture)) return;
      const key = nextKey++;
      const rec = { key, target: this, type, fn, capture: o.capture, once: o.once, passive: o.passive, internal: false, id: 0 };
      rec.id = host.addListener(id, type, o.capture, o.once, key);
      listeners.set(key, rec);
      list.push(rec);
    }
    removeEventListener(type, fn, options) {
      targetId(this);
      type = String(type);
      const capture = flatten(options).capture;
      const list = this[LIS];
      if (!list) return;
      const rec = list.find(r => r.type === type && r.fn === fn && r.capture === capture);
      if (!rec) return;
      host.removeListener(rec.id);
      drop(rec);
    }
    dispatchEvent(ev) {
      const tid = targetId(this);
      if (!(ev instanceof Event)) throw new TypeError('dispatchEvent: the argument is not an Event');
      if (ev[EV]) throw new DOMException('The event is already being dispatched.', 'InvalidStateError');
      const f = ev[F];
      const id = host.eventNew(f.type, f.bubbles, f.cancelable);
      if (f.prevented) host.evAct(id, 0);
      payloadToHost(ev, id);
      ev[EV] = id;
      events.set(id, ev);
      let canceled = false;
      try {
        canceled = host.dispatchEvent(tid, id);
      } finally {
        f.prevented = host.evGet(id, 6);
        f.target = this;
        f.stop = false;
        f.stopImmediate = false;
        ev[EV] = 0;
        events.delete(id);
        host.eventFree(id);
      }
      return !canceled;
    }
  }

  // ── nodes ───────────────────────────────────────────────────────────────
  // Strings in append/prepend/replaceWith become text nodes.
  function nodesOf(args, what) {
    return args.map(a => a instanceof Node ? a : wrap(host.createText(String(a)))).map(n => idOf(n, what));
  }
  class Node extends EventTarget {
    constructor() { illegal('Node'); super(); }
    get nodeType() { return host.nodeType(this[ID]); }
    get nodeName() {
      const t = host.nodeType(this[ID]);
      return t === 1 ? host.tagName(this[ID]) : t === 3 ? '#text' : t === 9 ? '#document' : t === 8 ? '#comment' : t === 4 ? '#cdata-section' : t === 11 ? '#document-fragment' : t === 10 ? 'html' : '#node';
    }
    get parentNode() { return wrap(host.nav(this[ID], 0)); }
    get parentElement() { return wrap(host.nav(this[ID], 1)); }
    get textContent() {
      const t = host.nodeType(this[ID]);
      return t === 9 || t === 10 ? null : host.getText(this[ID]);
    }
    set textContent(v) {
      const t = host.nodeType(this[ID]);
      if (t === 9 || t === 10) return;
      host.setText(this[ID], v == null ? '' : String(v));
    }
    appendChild(c) { host.appendChild(this[ID], idOf(c, 'appendChild')); return c; }
    remove() { host.remove(this[ID]); }
    get childNodes() { return wrapAll(host.childNodes(this[ID])); }
    get firstChild() { return wrap(host.nav(this[ID], 2)); }
    get lastChild() { return wrap(host.nav(this[ID], 3)); }
    get nextSibling() { return wrap(host.nav(this[ID], 4)); }
    get previousSibling() { return wrap(host.nav(this[ID], 5)); }
    insertBefore(node, ref) {
      const r = ref == null ? 0 : idOf(ref, 'insertBefore');
      host.insertBefore(this[ID], idOf(node, 'insertBefore'), r);
      return node;
    }
    hasChildNodes() { return host.nav(this[ID], 2) !== 0; }
    contains(other) { return other == null ? false : host.contains(this[ID], idOf(other, 'contains')); }
    get isConnected() { return host.isConnected(this[ID]); }
    removeChild(child) {
      const c = idOf(child, 'removeChild');
      if (host.nav(c, 0) !== this[ID]) throw new DOMException('The node to be removed is not a child of this node.', 'NotFoundError');
      host.remove(c);
      return child;
    }
  }

  class Text extends Node {
    constructor() { illegal('Text'); super(); }
    get data() { return host.getText(this[ID]); }
    set data(v) { host.setText(this[ID], v == null ? '' : String(v)); }
  }

  // ASCII whitespace (HTML), and splitting/collapsing on it.
  const WS = String.fromCharCode(9, 10, 12, 13, 32);
  const WS_RUN = new RegExp('[' + WS + ']+');
  function splitWs(s) { return String(s).split(WS_RUN).filter(x => x !== ''); }
  // A DOMTokenList over `class` (dom/'s class functions) or, when TA is set,
  // over another attribute (`output.htmlFor`), kept here.
  const TA = Symbol('token attribute');
  function attrTokens(l) {
    const v = host.getAttr(l[ID], l[TA]);
    const out = [];
    if (v !== null) for (const t of splitWs(v)) if (!out.includes(t)) out.push(t);
    return out;
  }
  function checkToken(t) {
    if (t === '') throw new DOMException('The token must not be empty.', 'SyntaxError');
    for (const c of WS) if (t.includes(c)) throw new DOMException("The token '" + t + "' contains whitespace.", 'InvalidCharacterError');
    return t;
  }
  function putTokens(l, toks) { host.setAttr(l[ID], l[TA], toks.join(' ')); }
  class DOMTokenList {
    constructor() { illegal('DOMTokenList'); }
    add(...tokens) {
      if (!this[TA]) { for (const t of tokens) host.addClass(this[ID], String(t)); return; }
      const toks = attrTokens(this);
      for (const t of tokens) { const s = checkToken(String(t)); if (!toks.includes(s)) toks.push(s); }
      putTokens(this, toks);
    }
    remove(...tokens) {
      if (!this[TA]) { for (const t of tokens) host.removeClass(this[ID], String(t)); return; }
      const gone = tokens.map(t => checkToken(String(t)));
      putTokens(this, attrTokens(this).filter(t => !gone.includes(t)));
    }
    toggle(t, force) {
      if (!this[TA]) {
        if (force === undefined) return host.toggleClass(this[ID], String(t));
        return host.setClass(this[ID], String(t), !!force);
      }
      const s = checkToken(String(t)), toks = attrTokens(this), has = toks.includes(s);
      const want = force === undefined ? !has : !!force;
      if (want && !has) putTokens(this, [...toks, s]);
      if (!want && has) putTokens(this, toks.filter(x => x !== s));
      return want;
    }
    contains(t) { return this[TA] ? attrTokens(this).includes(String(t)) : host.hasClass(this[ID], String(t)); }
    replace(a, b) {
      if (!this[TA]) return host.replaceClass(this[ID], String(a), String(b));
      const x = checkToken(String(a)), y = checkToken(String(b)), toks = attrTokens(this), i = toks.indexOf(x);
      if (i < 0) return false;
      toks[i] = y;
      putTokens(this, toks.filter((t, k) => toks.indexOf(t) === k));
      return true;
    }
    get value() { return host.getAttr(this[ID], this[TA] || 'class') || ''; }
    set value(v) { host.setAttr(this[ID], this[TA] || 'class', String(v)); }
    toString() { return this.value; }
    get length() { return this[TA] ? attrTokens(this).length : host.classCount(this[ID]); }
    item(i) {
      i = Number(i) | 0;
      if (this[TA]) { const toks = attrTokens(this); return i >= 0 && i < toks.length ? toks[i] : null; }
      return i >= 0 && i < this.length ? host.classAt(this[ID], i) : null;
    }
    [Symbol.iterator]() {
      if (this[TA]) return attrTokens(this)[Symbol.iterator]();
      const n = this.length, a = [];
      for (let i = 0; i < n; i++) a.push(host.classAt(this[ID], i));
      return a[Symbol.iterator]();
    }
  }
  function tokenList(id, attr) {
    const l = Object.create(DOMTokenList.prototype);
    Object.defineProperty(l, ID, { value: id });
    Object.defineProperty(l, TA, { value: attr || '' });
    return l;
  }

  // `el.style`: CSSOM's CSSStyleDeclaration over dom/'s inline style; any
  // other string property is a CSS property, camelCase or kebab-case.
  function cssName(k) {
    if (k.startsWith('--') || k.includes('-')) return k;
    if (k === 'cssFloat') return 'float';
    let s = k.replace(/[A-Z]/g, c => '-' + c.toLowerCase());
    if (s.startsWith('webkit-') || s.startsWith('moz-') || s.startsWith('ms-')) s = '-' + s;
    return s;
  }
  function cssPropertyLike(k) { return /^-?-?[a-zA-Z][a-zA-Z0-9-]*$/.test(k); }
  class CSSStyleDeclaration {
    constructor() { illegal('CSSStyleDeclaration'); }
    setProperty(p, v, priority) {
      if (this[COMPUTED]) noModification();
      host.styleSet(this[ID], String(p), v == null ? '' : String(v), priority == null ? '' : String(priority));
    }
    getPropertyValue(p) {
      if (this[COMPUTED]) return this[COMPUTED] === 'pseudo' || String(p).startsWith('--') ? '' : host.computedValue(this[ID], String(p));
      return host.styleGet(this[ID], String(p));
    }
    getPropertyPriority(p) { return this[COMPUTED] ? '' : host.stylePriority(this[ID], String(p)); }
    removeProperty(p) { if (this[COMPUTED]) noModification(); return host.styleRemove(this[ID], String(p)); }
    get cssText() { return this[COMPUTED] ? '' : host.styleText(this[ID]); }
    set cssText(v) { if (this[COMPUTED]) noModification(); host.setAttr(this[ID], 'style', v == null ? '' : String(v)); }
    get length() { return this[COMPUTED] ? COMPUTED_NAMES.length : host.styleCount(this[ID]); }
    item(i) {
      i = Number(i) | 0;
      if (i < 0 || i >= this.length) return '';
      return this[COMPUTED] ? COMPUTED_NAMES[i] : host.styleNameAt(this[ID], i);
    }
  }
  const STYLE_OUT = SUBSET.CSSStyleDeclaration.out;
  function styleOf(id) {
    const decl = Object.create(CSSStyleDeclaration.prototype);
    Object.defineProperty(decl, ID, { value: id });
    return new Proxy(decl, {
      get(t, k) {
        if (typeof k !== 'string' || k in t || Object.hasOwn(STYLE_OUT, k)) return Reflect.get(t, k, t);
        if (/^[0-9]+$/.test(k)) return t.item(Number(k));
        return cssPropertyLike(k) ? t.getPropertyValue(cssName(k)) : undefined;
      },
      set(t, k, v) {
        if (typeof k !== 'string' || k in t || Object.hasOwn(STYLE_OUT, k)) return Reflect.set(t, k, v, t);
        if (!cssPropertyLike(k)) return false;
        t.setProperty(cssName(k), v);
        return true;
      },
    });
  }

  // ── layout queries (v3) ─────────────────────────────────────────────────
  // Every host call below first brings the page's style and layout up to
  // date when the DOM changed (a forced synchronous layout, as browsers do).
  const R = Symbol('rect');
  class DOMRect {
    constructor(x, y, width, height) {
      this[R] = [Number(x === undefined ? 0 : x), Number(y === undefined ? 0 : y), Number(width === undefined ? 0 : width), Number(height === undefined ? 0 : height)];
    }
    get x() { return this[R][0]; }
    set x(v) { this[R][0] = Number(v); }
    get y() { return this[R][1]; }
    set y(v) { this[R][1] = Number(v); }
    get width() { return this[R][2]; }
    set width(v) { this[R][2] = Number(v); }
    get height() { return this[R][3]; }
    set height(v) { this[R][3] = Number(v); }
    get top() { const r = this[R]; return Math.min(r[1], r[1] + r[3]); }
    get right() { const r = this[R]; return Math.max(r[0], r[0] + r[2]); }
    get bottom() { const r = this[R]; return Math.max(r[1], r[1] + r[3]); }
    get left() { const r = this[R]; return Math.min(r[0], r[0] + r[2]); }
    toJSON() { return { x: this.x, y: this.y, width: this.width, height: this.height, top: this.top, right: this.right, bottom: this.bottom, left: this.left }; }
  }
  // host.boxMetrics(id) answers [hasBox, offsetParent, offsetLeft, offsetTop,
  // offsetWidth, offsetHeight, clientLeft, clientTop, clientWidth,
  // clientHeight, scrollWidth, scrollHeight, scrollLeft, scrollTop].
  function metric(el, i) { return host.boxMetrics(el[ID])[i]; }

  // ── scrolling (CSSOM View §4 window, §7 Element) ───────────────────────
  // Offsets are clamped by the host; a non-finite coordinate is 0 (CSSOM
  // "normalize non-finite values"). `behavior: 'smooth'` scrolls at once
  // (Veneer does not animate). A `scroll` event follows on the next frame.
  function finite(v) { v = Number(v); return Number.isFinite(v) ? v : 0; }
  // scrollTo/scrollBy arguments: (x, y) or an options dictionary; answers
  // [x, y], undefined members keeping `cur`.
  function scrollArgs(args, cur, relative) {
    let x = cur[0], y = cur[1];
    const base = relative ? 0 : null;
    if (args.length >= 2 && typeof args[0] !== 'object') {
      x = (relative ? cur[0] : 0) + finite(args[0]);
      y = (relative ? cur[1] : 0) + finite(args[1]);
    } else if (args.length >= 1 && args[0] != null && typeof args[0] === 'object') {
      const o = args[0];
      if (o.left !== undefined) x = (base === null ? 0 : cur[0]) + finite(o.left);
      if (o.top !== undefined) y = (base === null ? 0 : cur[1]) + finite(o.top);
    }
    return [x, y];
  }
  const ALIGN = { start: 0, center: 1, end: 2, nearest: 3 };
  // Event handler IDL attributes (`onscroll`): one listener per target,
  // replaced on assignment, removed by a non-function.
  const HANDLERS = Symbol('handlers');
  function getHandler(t, type) { const h = t[HANDLERS]; return h && h[type] ? h[type].fn : null; }
  function setHandler(t, type, v) {
    let h = t[HANDLERS];
    if (!h) { h = {}; Object.defineProperty(t, HANDLERS, { value: h }); }
    if (h[type]) { t.removeEventListener(type, h[type].wrapper); h[type] = null; }
    if (typeof v === 'function') {
      const rec = { fn: v, wrapper: function (e) { return rec.fn.call(this, e); } };
      h[type] = rec;
      t.addEventListener(type, rec.wrapper);
    }
  }

  // getComputedStyle's read-only declaration: resolved values from the host
  // ("" for a property it does not serialize).
  const COMPUTED = Symbol('computed');
  const COMPUTED_NAMES = ['display', 'position', 'box-sizing', 'visibility', 'width', 'height', 'min-width', 'min-height', 'max-width', 'max-height',
    'margin-top', 'margin-right', 'margin-bottom', 'margin-left', 'padding-top', 'padding-right', 'padding-bottom', 'padding-left',
    'top', 'right', 'bottom', 'left', 'z-index', 'overflow-x', 'overflow-y',
    'border-top-width', 'border-right-width', 'border-bottom-width', 'border-left-width',
    'border-top-style', 'border-right-style', 'border-bottom-style', 'border-left-style',
    'border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color',
    'color', 'background-color', 'opacity', 'font-size', 'font-family', 'font-weight', 'font-style', 'line-height', 'text-align', 'white-space',
    'flex-direction', 'flex-wrap', 'flex-grow', 'flex-shrink', 'flex-basis', 'order', 'justify-content', 'align-content', 'align-items', 'align-self',
    'row-gap', 'column-gap'];
  function noModification() {
    throw new DOMException('getComputedStyle answers a read-only declaration.', 'NoModificationAllowedError');
  }
  function computedStyleOf(id, pseudo) {
    const decl = Object.create(CSSStyleDeclaration.prototype);
    Object.defineProperty(decl, ID, { value: id });
    Object.defineProperty(decl, COMPUTED, { value: pseudo ? 'pseudo' : 'element' });
    return new Proxy(decl, {
      get(t, k) {
        if (typeof k !== 'string' || k in t || Object.hasOwn(STYLE_OUT, k)) return Reflect.get(t, k, t);
        if (/^[0-9]+$/.test(k)) return t.item(Number(k));
        return cssPropertyLike(k) ? t.getPropertyValue(cssName(k)) : undefined;
      },
      set(t, k, v) {
        if (typeof k !== 'string' || Object.hasOwn(STYLE_OUT, k)) return Reflect.set(t, k, v, t);
        noModification();
      },
    });
  }
  function getComputedStyle(el, pseudo) {
    if (!(el instanceof Element)) throw new TypeError("getComputedStyle: the argument is not an Element");
    const p = pseudo == null ? '' : String(pseudo);
    if (p !== '') out('getComputedStyle(element, pseudoElement)', 'computed styles of pseudo-elements are out of the DOM subset for now; every value reads as ""');
    return computedStyleOf(el[ID], p !== '');
  }
  function viewportAt(i) { return host.viewport()[i]; }

  const CL = Symbol('classList'), ST = Symbol('style');
  class Element extends Node {
    constructor() { illegal('Element'); super(); }
    get tagName() { return host.tagName(this[ID]); }
    get localName() { return host.localName(this[ID]); }
    get id() { return host.getAttr(this[ID], 'id') || ''; }
    set id(v) { host.setAttr(this[ID], 'id', String(v)); }
    get className() { return host.getAttr(this[ID], 'class') || ''; }
    set className(v) { host.setAttr(this[ID], 'class', String(v)); }
    getAttribute(n) { return host.getAttr(this[ID], attrName(this, n)); }
    setAttribute(n, v) { host.setAttr(this[ID], attrName(this, n), String(v)); }
    removeAttribute(n) { host.removeAttr(this[ID], attrName(this, n)); }
    hasAttribute(n) { return host.hasAttr(this[ID], attrName(this, n)); }
    toggleAttribute(n, force) {
      n = attrName(this, n);
      const has = host.hasAttr(this[ID], n);
      const want = force === undefined ? !has : !!force;
      if (want && !has) host.setAttr(this[ID], n, '');
      if (!want && has) host.removeAttr(this[ID], n);
      return want;
    }
    get classList() {
      let l = this[CL];
      if (!l) { l = tokenList(this[ID]); Object.defineProperty(this, CL, { value: l }); }
      return l;
    }
    get style() {
      let s = this[ST];
      if (!s) { s = styleOf(this[ID]); Object.defineProperty(this, ST, { value: s }); }
      return s;
    }
    get hidden() { return host.hasAttr(this[ID], 'hidden'); }
    set hidden(v) { this.toggleAttribute('hidden', !!v); }
    // contenteditable (FORMS.md).
    get isContentEditable() { return host.isEditable(this[ID]); }
    get contentEditable() { return host.contentEditable(this[ID]); }
    set contentEditable(v) {
      const s = String(v).toLowerCase();
      if (s === 'inherit') host.removeAttr(this[ID], 'contenteditable');
      else if (s === 'true' || s === 'false' || s === 'plaintext-only') host.setAttr(this[ID], 'contenteditable', s);
      else throw new DOMException('The value provided (' + String(v) + ') is not one of true, false, plaintext-only, or inherit.', 'SyntaxError');
    }
    get innerText() { return host.innerText(this[ID]); }
    // innerHTML / outerHTML: the getters serialize (HTML §13.3), the setters
    // parse with the fragment parser (dom/html.dado; scripts in it never run).
    get innerHTML() { return host.innerHTML(this[ID]); }
    set innerHTML(v) { host.setInnerHTML(this[ID], v == null ? '' : String(v)); }
    get outerHTML() { return host.outerHTML(this[ID]); }
    set outerHTML(v) { host.setOuterHTML(this[ID], v == null ? '' : String(v)); }
    insertAdjacentHTML(position, html) {
      if (arguments.length < 2) throw new TypeError("Failed to execute 'insertAdjacentHTML' on 'Element': 2 arguments required.");
      host.insertAdjacentHTML(this[ID], String(position), String(html));
    }
    // Pointer capture (Pointer Events §10; the mouse is pointer 1).
    setPointerCapture(id) { host.pointerCapture(this[ID], 0, Number(id) | 0); }
    releasePointerCapture(id) { host.pointerCapture(this[ID], 1, Number(id) | 0); }
    hasPointerCapture(id) { return host.pointerCapture(this[ID], 2, Number(id) | 0); }
    set innerText(v) { host.setInnerText(this[ID], v == null ? '' : String(v)); }
    // HTMLElement.click(): an untrusted MouseEvent `click` with activation
    // behaviour (a checkbox toggles, a submit button submits; dom/).
    click() { host.click(this[ID]); }
    focus(options) { host.focus(this[ID], !!(options != null && typeof options === 'object' && options.preventScroll)); }
    blur() { host.blur(this[ID]); }
    get tabIndex() {
      const n = htmlInt(host.getAttr(this[ID], 'tabindex'));
      return n !== null ? n : defaultTabIndex(this);
    }
    set tabIndex(v) { host.setAttr(this[ID], 'tabindex', String(Number(v) | 0)); }
    querySelector(s) { return wrap(host.query(this[ID], String(s))); }
    querySelectorAll(s) { return wrapAll(host.queryAll(this[ID], String(s))); }
    matches(s) { return host.matches(this[ID], String(s)); }
    closest(s) { return wrap(host.closest(this[ID], String(s))); }
    get children() { return wrapAll(host.children(this[ID])); }
    get firstElementChild() { return wrap(host.nav(this[ID], 6)); }
    get lastElementChild() { return wrap(host.nav(this[ID], 7)); }
    get nextElementSibling() { return wrap(host.nav(this[ID], 8)); }
    get previousElementSibling() { return wrap(host.nav(this[ID], 9)); }
    get childElementCount() { return host.childElementCount(this[ID]); }
    getElementsByTagName(t) { return wrapAll(host.byTag(this[ID], String(t))); }
    getBoundingClientRect() { const r = host.boundingRect(this[ID]); return new DOMRect(r[0], r[1], r[2], r[3]); }
    getClientRects() {
      const a = host.clientRects(this[ID]), list = [];
      for (let i = 0; i + 3 < a.length; i += 4) list.push(new DOMRect(a[i], a[i + 1], a[i + 2], a[i + 3]));
      return list;
    }
    get offsetParent() { return wrap(metric(this, 1)); }
    get offsetLeft() { return Math.round(metric(this, 2)); }
    get offsetTop() { return Math.round(metric(this, 3)); }
    get offsetWidth() { return Math.round(metric(this, 4)); }
    get offsetHeight() { return Math.round(metric(this, 5)); }
    get clientLeft() { return Math.round(metric(this, 6)); }
    get clientTop() { return Math.round(metric(this, 7)); }
    get clientWidth() { return Math.round(metric(this, 8)); }
    get clientHeight() { return Math.round(metric(this, 9)); }
    get scrollWidth() { return Math.round(metric(this, 10)); }
    get scrollHeight() { return Math.round(metric(this, 11)); }
    get scrollLeft() { return metric(this, 12); }
    set scrollLeft(v) { host.scrollSet(this[ID], finite(v), metric(this, 13)); }
    get scrollTop() { return metric(this, 13); }
    set scrollTop(v) { host.scrollSet(this[ID], metric(this, 12), finite(v)); }
    scrollTo(...args) { const p = scrollArgs(args, [metric(this, 12), metric(this, 13)], false); host.scrollSet(this[ID], p[0], p[1]); }
    scroll(...args) { this.scrollTo(...args); }
    scrollBy(...args) { const p = scrollArgs(args, [metric(this, 12), metric(this, 13)], true); host.scrollSet(this[ID], p[0], p[1]); }
    scrollIntoView(arg) {
      let block = 'start', inline = 'nearest';
      if (arg === false) block = 'end';
      else if (arg != null && typeof arg === 'object') {
        if (arg.block !== undefined) block = String(arg.block);
        if (arg.inline !== undefined) inline = String(arg.inline);
      }
      if (!(block in ALIGN)) throw new TypeError("scrollIntoView: '" + block + "' is not a valid value for block");
      if (!(inline in ALIGN)) throw new TypeError("scrollIntoView: '" + inline + "' is not a valid value for inline");
      host.scrollIntoView(this[ID], ALIGN[block], ALIGN[inline]);
    }
    get onscroll() { return getHandler(this, 'scroll'); }
    set onscroll(v) { setHandler(this, 'scroll', v); }
    append(...nodes) { for (const c of nodesOf(nodes, 'append')) host.appendChild(this[ID], c); }
    prepend(...nodes) {
      const first = host.nav(this[ID], 2);
      for (const c of nodesOf(nodes, 'prepend')) host.insertBefore(this[ID], c, first);
    }
    replaceWith(...nodes) {
      const parent = host.nav(this[ID], 0);
      const ids = nodesOf(nodes, 'replaceWith');
      if (!parent) return;
      for (const c of ids) if (c !== this[ID]) host.insertBefore(parent, c, this[ID]);
      if (!ids.includes(this[ID])) host.remove(this[ID]);
    }
  }
  // Attribute names are lowercased on HTML elements (DOM "qualified name").
  function attrName(el, n) {
    n = String(n);
    return host.isHtml(el[ID]) ? n.toLowerCase() : n;
  }

  // ── form controls (FORMS.md "Scripting: DOM additions") ─────────────────
  // The state of a control (value, checkedness, selectedness, selection,
  // validity) is dom/'s (dom/forms.dado over forms/), never an attribute;
  // the reflected members (`name`, `disabled`, `maxLength`, …) are the
  // attributes. Collections are array snapshots, as every list here.

  // HTML "rules for parsing integers" / "… floating-point number values":
  // the number at the start of `s` after ASCII whitespace, or null.
  const INT_RE = /^[-+]?[0-9]+/;
  const FLOAT_RE = /^[-+]?([0-9]+([.][0-9]+)?|[.][0-9]+)([eE][-+]?[0-9]+)?/;
  function leadingNumber(s, re) {
    if (s === null || s === undefined) return null;
    s = String(s);
    let i = 0;
    while (i < s.length && WS.includes(s[i])) i++;
    const m = re.exec(s.slice(i));
    if (!m) return null;
    const n = Number(m[0]);
    return Number.isFinite(n) ? n : null;
  }
  function htmlInt(s) { return leadingNumber(s, INT_RE); }
  function htmlFloat(s) { return leadingNumber(s, FLOAT_RE); }
  // HTML's default tabIndex: 0 for the elements that are focusable by
  // default, -1 for the rest.
  const FOCUSABLE_TAGS = new Set(['a', 'area', 'button', 'frame', 'iframe', 'input', 'object', 'select', 'textarea', 'summary']);
  function defaultTabIndex(el) {
    const id = el[ID];
    return host.isHtml(id) && FOCUSABLE_TAGS.has(host.localName(id)) ? 0 : -1;
  }

  // Members as data: a function is a method, an object an accessor.
  function defineMembers(cls, members) {
    for (const k of Object.keys(members)) {
      const d = members[k];
      const desc = typeof d === 'function' ? { value: d, writable: true } : Object.assign({}, d);
      desc.configurable = true;
      desc.enumerable = false;
      Object.defineProperty(cls.prototype, k, desc);
    }
  }
  // HTML "reflect" (§2.6.1) for the attribute kinds the form members use.
  const reflect = {
    str(a) {
      return { get() { return host.getAttr(this[ID], a) || ''; }, set(v) { host.setAttr(this[ID], a, String(v)); } };
    },
    bool(a) {
      return {
        get() { return host.hasAttr(this[ID], a); },
        set(v) { if (v) host.setAttr(this[ID], a, ''); else host.removeAttr(this[ID], a); },
      };
    },
    // long (min -2^31), limited to non-negative (min 0) or to positive
    // numbers (min 1): below `min` reads as `def`, and setting it throws.
    num(a, def, min) {
      return {
        get() { const n = htmlInt(host.getAttr(this[ID], a)); return n === null || n < min ? def : n; },
        set(v) {
          const n = Number(v) | 0;
          if (n < min) throw new DOMException('The value provided (' + n + ') is outside the range [' + min + ', 2147483647].', 'IndexSizeError');
          host.setAttr(this[ID], a, String(n));
        },
      };
    },
    // An enumerated attribute (lowercase keywords).
    enumerated(a, values, missing, invalid) {
      return {
        get() {
          const v = host.getAttr(this[ID], a);
          if (v === null) return missing;
          const l = v.toLowerCase();
          return values.includes(l) ? l : invalid;
        },
        set(v) { host.setAttr(this[ID], a, String(v)); },
      };
    },
  };
  const LONG_MIN = -2147483648;
  const METHODS = ['get', 'post', 'dialog'];
  const ENCTYPES = ['application/x-www-form-urlencoded', 'multipart/form-data', 'text/plain'];
  function nameOf(el) { return host.getAttr(el[ID], 'name') || ''; }
  // [LegacyNullToEmptyString] DOMString.
  function valueText(v) { return v === null ? '' : String(v); }

  const FORM_OWNER = { get() { return wrap(host.fFormOf(this[ID])); } };
  const LABELS = { get() { return wrapAll(host.fLabels(this[ID])); } };
  const VALUE = { get() { return host.fValue(this[ID]); }, set(v) { host.fSetValue(this[ID], valueText(v)); } };
  const DEFAULT_VALUE = { get() { return host.fDefaultValue(this[ID]); }, set(v) { host.fSetDefaultValue(this[ID], valueText(v)); } };
  const TYPE = { get() { return host.fType(this[ID]); } };
  const COMMON = {
    name: reflect.str('name'), disabled: reflect.bool('disabled'), autofocus: reflect.bool('autofocus'),
    form: FORM_OWNER, labels: LABELS,
  };

  // ValidityState: live (each flag reads the control's state now).
  const VALIDITY_BITS = {
    valueMissing: 1, typeMismatch: 2, patternMismatch: 4, tooLong: 8, tooShort: 16,
    rangeUnderflow: 32, rangeOverflow: 64, stepMismatch: 128, badInput: 256, customError: 512,
  };
  class ValidityState {
    constructor() { illegal('ValidityState'); }
    get valid() { return host.fValidity(this[ID]) === 0; }
  }
  for (const k of Object.keys(VALIDITY_BITS)) {
    const bit = VALIDITY_BITS[k];
    Object.defineProperty(ValidityState.prototype, k, { get() { return (host.fValidity(this[ID]) & bit) !== 0; }, configurable: true, enumerable: false });
  }
  const VS = Symbol('validity');
  function validityOf(el) {
    let v = el[VS];
    if (!v) {
      v = Object.create(ValidityState.prototype);
      Object.defineProperty(v, ID, { value: el[ID] });
      Object.defineProperty(el, VS, { value: v });
    }
    return v;
  }
  const VALIDATION = {
    willValidate: { get() { return host.fBool(this[ID], 3); } },
    validity: { get() { return validityOf(this); } },
    validationMessage: { get() { return host.fMessage(this[ID]); } },
    checkValidity() { return host.fCheckValidity(this[ID], false); },
    reportValidity() { return host.fCheckValidity(this[ID], true); },
    setCustomValidity(m) {
      if (arguments.length < 1) throw new TypeError('setCustomValidity: 1 argument required');
      host.fSetCustomValidity(this[ID], String(m));
    },
  };

  // Selection in UTF-16 code units (host.fSelection: [start, end, direction]
  // or null where the selection APIs do not apply).
  // Chrome on Linux (and Windows) reads a 'none' direction as 'forward'.
  const DIRECTIONS = ['forward', 'forward', 'backward'];
  const SET_DIRECTIONS = ['none', 'forward', 'backward'];
  const RANGE_MODES = ['select', 'start', 'end', 'preserve'];
  function unsigned(v) { return Number(v) >>> 0; }
  const SELECTION_API = {
    select() { host.fSelect(this[ID]); },
    selectionStart: {
      get() { const r = host.fSelection(this[ID]); return r ? r[0] : null; },
      set(v) {
        const r = host.fSelection(this[ID]), s = unsigned(v);
        host.fSetSelection(this[ID], s, r ? Math.max(s, r[1]) : s, r ? SET_DIRECTIONS[r[2]] : 'none');
      },
    },
    selectionEnd: {
      get() { const r = host.fSelection(this[ID]); return r ? r[1] : null; },
      set(v) { const r = host.fSelection(this[ID]); host.fSetSelection(this[ID], r ? r[0] : 0, unsigned(v), r ? SET_DIRECTIONS[r[2]] : 'none'); },
    },
    selectionDirection: {
      get() { const r = host.fSelection(this[ID]); return r ? DIRECTIONS[r[2]] : null; },
      set(v) { const r = host.fSelection(this[ID]); host.fSetSelection(this[ID], r ? r[0] : 0, r ? r[1] : 0, String(v)); },
    },
    setSelectionRange(start, end, direction) {
      host.fSetSelection(this[ID], unsigned(start), unsigned(end), direction === undefined ? 'none' : String(direction));
    },
    setRangeText(text, start, end, mode) {
      if (arguments.length < 1) throw new TypeError('setRangeText: 1 argument required');
      if (arguments.length < 3) { host.fSetRangeText(this[ID], String(text), -1, -1, 'preserve'); return; }
      const m = mode === undefined ? 'preserve' : String(mode);
      if (!RANGE_MODES.includes(m)) throw new TypeError("setRangeText: '" + m + "' is not a valid SelectionMode");
      host.fSetRangeText(this[ID], String(text), unsigned(start), unsigned(end), m);
    },
  };
  const FORM_ACTION = {
    formAction: reflect.str('formaction'),
    formMethod: reflect.enumerated('formmethod', METHODS, '', 'get'),
    formEnctype: reflect.enumerated('formenctype', ENCTYPES, '', ENCTYPES[0]),
    formTarget: reflect.str('formtarget'),
    formNoValidate: reflect.bool('formnovalidate'),
  };

  // ── collections: array snapshots with item/namedItem and named access ──
  const OWNER = Symbol('owner');
  class HTMLCollection extends Array {
    constructor() { illegal('HTMLCollection'); super(); }
    static get [Symbol.species]() { return Array; }
    item(i) { i = unsigned(i); return i < this.length ? this[i] : null; }
    namedItem(name) {
      name = String(name);
      if (name === '') return null;
      for (const el of this) if (el.id === name || nameOf(el) === name) return el;
      return null;
    }
  }
  class HTMLFormControlsCollection extends HTMLCollection {
    constructor() { illegal('HTMLFormControlsCollection'); super(); }
    // Several controls with that name or id: a RadioNodeList of them.
    namedItem(name) {
      name = String(name);
      if (name === '') return null;
      const hits = this.filter(el => el.id === name || nameOf(el) === name);
      return hits.length === 0 ? null : hits.length === 1 ? hits[0] : radioNodeList(hits);
    }
  }
  class HTMLOptionsCollection extends HTMLCollection {
    constructor() { illegal('HTMLOptionsCollection'); super(); }
    get selectedIndex() { return host.fIndex(this[OWNER]); }
    set selectedIndex(v) { host.fSetIndex(this[OWNER], Number(v) | 0); }
  }
  function isRadio(el) { return el instanceof HTMLInputElement && host.fType(el[ID]) === 'radio'; }
  class RadioNodeList extends Array {
    constructor() { illegal('RadioNodeList'); super(); }
    static get [Symbol.species]() { return Array; }
    item(i) { i = unsigned(i); return i < this.length ? this[i] : null; }
    get value() {
      for (const el of this) if (isRadio(el) && host.fBool(el[ID], 0)) return host.fValue(el[ID]);
      return '';
    }
    set value(v) {
      v = String(v);
      for (const el of this) {
        if (isRadio(el) && host.fValue(el[ID]) === v) { host.fSetBool(el[ID], 0, true); return; }
      }
    }
  }
  function radioNodeList(list) { return Object.setPrototypeOf(list.slice(), RadioNodeList.prototype); }
  // Makes array `nodes` a collection of `proto`, with named access by id and
  // name (the first element wins; in a form's elements several make a
  // RadioNodeList). Names that are indices or members are not added.
  function collection(proto, nodes, owner) {
    Object.setPrototypeOf(nodes, proto);
    if (owner !== undefined) Object.defineProperty(nodes, OWNER, { value: owner });
    const names = new Map();
    for (const el of nodes) {
      for (const k of [el.id, nameOf(el)]) {
        if (!k) continue;
        let l = names.get(k);
        if (!l) { l = []; names.set(k, l); }
        if (!l.includes(el)) l.push(el);
      }
    }
    const several = proto === HTMLFormControlsCollection.prototype;
    for (const [k, l] of names) {
      if (k in nodes || /^[0-9]+$/.test(k)) continue;
      Object.defineProperty(nodes, k, { value: several && l.length > 1 ? radioNodeList(l) : l[0], configurable: true, enumerable: false });
    }
    return nodes;
  }

  // ── the element interfaces ─────────────────────────────────────────────
  class HTMLElement extends Element { constructor() { illegal('HTMLElement'); super(); } }
  class HTMLFormElement extends HTMLElement { constructor() { illegal('HTMLFormElement'); super(); } }
  class HTMLInputElement extends HTMLElement { constructor() { illegal('HTMLInputElement'); super(); } }
  class HTMLTextAreaElement extends HTMLElement { constructor() { illegal('HTMLTextAreaElement'); super(); } }
  class HTMLSelectElement extends HTMLElement { constructor() { illegal('HTMLSelectElement'); super(); } }
  class HTMLOptionElement extends HTMLElement { constructor() { illegal('HTMLOptionElement'); super(); } }
  class HTMLOptGroupElement extends HTMLElement { constructor() { illegal('HTMLOptGroupElement'); super(); } }
  class HTMLButtonElement extends HTMLElement { constructor() { illegal('HTMLButtonElement'); super(); } }
  class HTMLLabelElement extends HTMLElement { constructor() { illegal('HTMLLabelElement'); super(); } }
  class HTMLFieldSetElement extends HTMLElement { constructor() { illegal('HTMLFieldSetElement'); super(); } }
  class HTMLLegendElement extends HTMLElement { constructor() { illegal('HTMLLegendElement'); super(); } }
  class HTMLOutputElement extends HTMLElement { constructor() { illegal('HTMLOutputElement'); super(); } }
  class HTMLProgressElement extends HTMLElement { constructor() { illegal('HTMLProgressElement'); super(); } }
  class HTMLMeterElement extends HTMLElement { constructor() { illegal('HTMLMeterElement'); super(); } }
  // ── <canvas> (SCRIPTING.md "Canvas"; canvas/, host cv*) ─────────────────
  // A context wrapper keeps a mirror of the drawing state its getters read
  // (saved and restored with it), so a getter never crosses to the host and
  // a style set to the value it already has is not sent again. Gradients,
  // patterns and Path2D paths are host objects by handle, released when
  // their wrapper is collected.
  const CTX = Symbol('context'), OBJ = Symbol('object'), CANVAS = Symbol('canvas'), CST = Symbol('state'), STACK = Symbol('stack');
  const IMG = Symbol('imagedata'), TM = Symbol('metrics'), MX = Symbol('matrix'), OPAQUE = Symbol('opaque');
  const released = typeof FinalizationRegistry === 'function' ? new FinalizationRegistry(h => host.cvFree(h)) : null;
  function hostObject(proto, h) {
    const o = Object.create(proto);
    Object.defineProperty(o, OBJ, { value: h });
    if (released) released.register(o, h);
    return o;
  }
  function need(args, n, method, iface) {
    if (args.length < n) throw new TypeError("Failed to execute '" + method + "' on '" + iface + "': " + n + ' argument' + (n === 1 ? '' : 's') + ' required, but only ' + args.length + ' present.');
  }
  function finiteArg(v, method, iface) {
    const n = +v;
    if (!Number.isFinite(n)) throw new TypeError("Failed to execute '" + method + "' on '" + iface + "': The provided double value is non-finite.");
    return n;
  }
  function canvasState() {
    return {
      fill: '#000000', fillRaw: '#000000', stroke: '#000000', strokeRaw: '#000000', lineWidth: 1, lineCap: 'butt', lineJoin: 'miter',
      miterLimit: 10, dash: [], dashOffset: 0, alpha: 1, gco: 'source-over', shadowBlur: 0, shadowColor: 'rgba(0, 0, 0, 0)',
      shadowX: 0, shadowY: 0, smoothing: true, quality: 'low', font: '10px sans-serif', textAlign: 'start', textBaseline: 'alphabetic',
      direction: 'inherit', fontRaw: '10px sans-serif',
    };
  }
  const CANVAS_WORDS = {
    lineCap: ['butt', 'round', 'square'], lineJoin: ['round', 'bevel', 'miter'], textAlign: ['start', 'end', 'left', 'right', 'center'],
    textBaseline: ['top', 'hanging', 'middle', 'alphabetic', 'ideographic', 'bottom'], direction: ['ltr', 'rtl', 'inherit'],
    imageSmoothingQuality: ['low', 'medium', 'high'],
  };
  const CTX2D = 'CanvasRenderingContext2D';
  // An `<img>` or `<canvas>` for drawImage/createPattern (other sources are out).
  function imageSource(image, method) {
    if (!(image instanceof Element) || !host.isHtml(image[ID]) || !['img', 'canvas'].includes(host.localName(image[ID]))) {
      throw new TypeError("Failed to execute '" + method + "' on '" + CTX2D + "': The provided value is not of type '(HTMLImageElement or HTMLCanvasElement)'.");
    }
    return image[ID];
  }
  function fillRule(r, method) {
    if (r === undefined) return false;
    const s = String(r);
    if (s === 'nonzero') return false;
    if (s === 'evenodd') return true;
    throw new TypeError("Failed to execute '" + method + "' on '" + CTX2D + "': The provided value '" + s + "' is not a valid enum value of type CanvasFillRule.");
  }
  // roundRect's radii (HTML §4.12.5.1.6): 1–4 numbers or {x, y}; null when
  // one is not finite (nothing is drawn); RangeError when negative.
  function roundRadii(radii, method) {
    const list = Array.isArray(radii) ? radii : [radii === undefined ? 0 : radii];
    if (list.length < 1 || list.length > 4) throw new RangeError("Failed to execute '" + method + "': " + list.length + ' radii provided. Between one and four radii are necessary.');
    const r = [];
    for (const v of list) {
      let x, y;
      if (v !== null && typeof v === 'object') { x = +(v.x === undefined ? 0 : v.x); y = +(v.y === undefined ? 0 : v.y); }
      else { x = +v; y = x; }
      if (!Number.isFinite(x) || !Number.isFinite(y)) return null;
      if (x < 0 || y < 0) throw new RangeError("Failed to execute '" + method + "': Radius value " + (x < 0 ? x : y) + ' is negative.');
      r.push(x, y);
    }
    const c = (i) => [r[2 * i], r[2 * i + 1]];
    let q;
    if (list.length === 1) q = [c(0), c(0), c(0), c(0)];
    else if (list.length === 2) q = [c(0), c(1), c(0), c(1)];
    else if (list.length === 3) q = [c(0), c(1), c(2), c(1)];
    else q = [c(0), c(1), c(2), c(3)];
    return [q[0][0], q[0][1], q[1][0], q[1][1], q[2][0], q[2][1], q[3][0], q[3][1]];
  }
  // The path verbs CanvasRenderingContext2D and Path2D share (CanvasPath):
  // `target(this)` is the host target (a context handle, or −Path2D handle).
  function pathMembers(iface, target) {
    return {
      closePath() { host.cvPath(target(this), 1); },
      moveTo(x, y) { need(arguments, 2, 'moveTo', iface); host.cvPath(target(this), 2, +x, +y); },
      lineTo(x, y) { need(arguments, 2, 'lineTo', iface); host.cvPath(target(this), 3, +x, +y); },
      quadraticCurveTo(cx, cy, x, y) { need(arguments, 4, 'quadraticCurveTo', iface); host.cvPath(target(this), 4, +cx, +cy, +x, +y); },
      bezierCurveTo(a, b, c, d, x, y) { need(arguments, 6, 'bezierCurveTo', iface); host.cvPath(target(this), 5, +a, +b, +c, +d, +x, +y); },
      arcTo(x1, y1, x2, y2, r) {
        need(arguments, 5, 'arcTo', iface);
        if (+r < 0) throw new DOMException("Failed to execute 'arcTo' on '" + iface + "': The radius provided (" + (+r) + ') is negative.', 'IndexSizeError');
        host.cvPath(target(this), 8, +x1, +y1, +x2, +y2, +r);
      },
      rect(x, y, w, h) { need(arguments, 4, 'rect', iface); host.cvPath(target(this), 9, +x, +y, +w, +h); },
      roundRect(x, y, w, h, radii) {
        need(arguments, 4, 'roundRect', iface);
        const r = roundRadii(radii, 'roundRect');
        if (r === null) return;
        host.cvRoundRect(target(this), +x, +y, +w, +h, ...r);
      },
      arc(x, y, r, a0, a1, ccw) {
        need(arguments, 5, 'arc', iface);
        if (+r < 0) throw new DOMException("Failed to execute 'arc' on '" + iface + "': The radius provided (" + (+r) + ') is negative.', 'IndexSizeError');
        host.cvPath(target(this), 6, +x, +y, +r, +a0, +a1, ccw ? 1 : 0);
      },
      ellipse(x, y, rx, ry, rot, a0, a1, ccw) {
        need(arguments, 7, 'ellipse', iface);
        if (+rx < 0 || +ry < 0) throw new DOMException("Failed to execute 'ellipse' on '" + iface + "': The " + (+rx < 0 ? 'major-axis' : 'minor-axis') + ' radius provided (' + (+rx < 0 ? +rx : +ry) + ') is negative.', 'IndexSizeError');
        host.cvPath(target(this), 7, +x, +y, +rx, +ry, +rot, +a0, +a1, ccw ? 1 : 0);
      },
    };
  }

  class CanvasGradient {
    constructor() { illegal('CanvasGradient'); }
    addColorStop(offset, color) {
      need(arguments, 2, 'addColorStop', 'CanvasGradient');
      const o = finiteArg(offset, 'addColorStop', 'CanvasGradient');
      const c = String(color);
      const r = host.cvStop(this[OBJ], o, c);
      if (r === 1) throw new DOMException("Failed to execute 'addColorStop' on 'CanvasGradient': The provided value (" + o + ') is outside the range (0.0, 1.0).', 'IndexSizeError');
      if (r === 2) throw new DOMException("Failed to execute 'addColorStop' on 'CanvasGradient': The value provided ('" + c + "') could not be parsed as a color.", 'SyntaxError');
    }
  }
  class CanvasPattern {
    constructor() { illegal('CanvasPattern'); }
    setTransform(m) {
      const t = matrixInit(m);
      host.cvPatternTransform(this[OBJ], t[0], t[1], t[2], t[3], t[4], t[5]);
    }
  }

  // DOMMatrix, the 2D part (getTransform, setTransform's argument).
  class DOMMatrix {
    constructor(init) {
      let v = [1, 0, 0, 1, 0, 0];
      if (Array.isArray(init)) {
        if (init.length !== 6) throw new TypeError("Failed to construct 'DOMMatrix': The sequence must contain 6 elements for a 2D matrix.");
        v = init.map(Number);
      } else if (typeof init === 'string' && init.trim() !== '') {
        const m = /^matrix[(]([^)]*)[)]$/.exec(init.trim());
        if (!m) throw new DOMException("Failed to construct 'DOMMatrix': only matrix(a, b, c, d, e, f) strings are in the DOM subset.", 'SyntaxError');
        v = m[1].split(',').map(Number);
      }
      Object.defineProperty(this, MX, { value: v, writable: true });
    }
    get a() { return this[MX][0]; } set a(x) { this[MX][0] = +x; }
    get b() { return this[MX][1]; } set b(x) { this[MX][1] = +x; }
    get c() { return this[MX][2]; } set c(x) { this[MX][2] = +x; }
    get d() { return this[MX][3]; } set d(x) { this[MX][3] = +x; }
    get e() { return this[MX][4]; } set e(x) { this[MX][4] = +x; }
    get f() { return this[MX][5]; } set f(x) { this[MX][5] = +x; }
    get m11() { return this[MX][0]; } set m11(x) { this[MX][0] = +x; }
    get m12() { return this[MX][1]; } set m12(x) { this[MX][1] = +x; }
    get m21() { return this[MX][2]; } set m21(x) { this[MX][2] = +x; }
    get m22() { return this[MX][3]; } set m22(x) { this[MX][3] = +x; }
    get m41() { return this[MX][4]; } set m41(x) { this[MX][4] = +x; }
    get m42() { return this[MX][5]; } set m42(x) { this[MX][5] = +x; }
    get is2D() { return true; }
    get isIdentity() { const v = this[MX]; return v[0] === 1 && v[1] === 0 && v[2] === 0 && v[3] === 1 && v[4] === 0 && v[5] === 0; }
    multiply(o) {
      const m = this[MX], n = matrixInit(o);
      return new DOMMatrix([m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3],
        m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]]);
    }
    translate(tx, ty) { return this.multiply([1, 0, 0, 1, +tx || 0, +ty || 0]); }
    scale(sx, sy) { const x = sx === undefined ? 1 : +sx; return this.multiply([x, 0, 0, sy === undefined ? x : +sy, 0, 0]); }
    inverse() {
      const m = this[MX], det = m[0] * m[3] - m[1] * m[2];
      if (det === 0) return new DOMMatrix([NaN, NaN, NaN, NaN, NaN, NaN]);
      const a = m[3] / det, b = -m[1] / det, c = -m[2] / det, d = m[0] / det;
      return new DOMMatrix([a, b, c, d, -(a * m[4] + c * m[5]), -(b * m[4] + d * m[5])]);
    }
    toString() { return 'matrix(' + this[MX].join(', ') + ')'; }
    toJSON() { const v = this[MX]; return { a: v[0], b: v[1], c: v[2], d: v[3], e: v[4], f: v[5], is2D: true, isIdentity: this.isIdentity }; }
  }
  // A DOMMatrix2DInit (or a DOMMatrix, or [a … f]) as six numbers.
  function matrixInit(m) {
    if (m === undefined || m === null) return [1, 0, 0, 1, 0, 0];
    if (m instanceof DOMMatrix) return m[MX].slice();
    if (Array.isArray(m)) return m.map(Number);
    const pick = (a, b, d) => +(m[a] !== undefined ? m[a] : m[b] !== undefined ? m[b] : d);
    return [pick('a', 'm11', 1), pick('b', 'm12', 0), pick('c', 'm21', 0), pick('d', 'm22', 1), pick('e', 'm41', 0), pick('f', 'm42', 0)];
  }

  class ImageData {
    constructor(a, b, c) {
      let data, w, h;
      if (a instanceof Uint8ClampedArray) {
        need(arguments, 2, 'constructor', 'ImageData');
        w = b >>> 0;
        if (w === 0 || a.length % 4 !== 0 || (a.length / 4) % w !== 0) throw new DOMException("Failed to construct 'ImageData': The input data length is not a multiple of (4 * width).", 'IndexSizeError');
        h = c === undefined ? a.length / 4 / w : c >>> 0;
        if (h * w * 4 !== a.length) throw new DOMException("Failed to construct 'ImageData': The input data length is not equal to (4 * width * height).", 'IndexSizeError');
        data = a;
      } else {
        need(arguments, 2, 'constructor', 'ImageData');
        w = a >>> 0;
        h = b >>> 0;
        if (w === 0 || h === 0) throw new DOMException("Failed to construct 'ImageData': The source " + (w === 0 ? 'width' : 'height') + ' is zero or not a number.', 'IndexSizeError');
        if (w * h > 268435456) throw new RangeError("Failed to construct 'ImageData': Out of memory at ImageData creation.");
        data = new Uint8ClampedArray(w * h * 4);
      }
      Object.defineProperty(this, IMG, { value: { w, h, data } });
    }
    get width() { return this[IMG].w; }
    get height() { return this[IMG].h; }
    get data() { return this[IMG].data; }
    get colorSpace() { return 'srgb'; }
  }

  class TextMetrics {
    constructor() { illegal('TextMetrics'); }
    get width() { return this[TM][0]; }
    get actualBoundingBoxLeft() { return this[TM][1]; }
    get actualBoundingBoxRight() { return this[TM][2]; }
    get actualBoundingBoxAscent() { return this[TM][3]; }
    get actualBoundingBoxDescent() { return this[TM][4]; }
    get fontBoundingBoxAscent() { return this[TM][5]; }
    get fontBoundingBoxDescent() { return this[TM][6]; }
    get hangingBaseline() { return this[TM][7]; }
    get alphabeticBaseline() { return this[TM][8]; }
    get ideographicBaseline() { return this[TM][9]; }
  }

  class Path2D {
    constructor(arg) {
      let h;
      if (arg instanceof Path2D) h = host.cvPathNew(1, arg[OBJ]);
      else if (arg !== undefined) h = host.cvPathNew(2, String(arg));
      else h = host.cvPathNew(0, 0);
      Object.defineProperty(this, OBJ, { value: h });
      if (released) released.register(this, h);
    }
    addPath(path, transform) {
      if (!(path instanceof Path2D)) throw new TypeError("Failed to execute 'addPath' on 'Path2D': parameter 1 is not of type 'Path2D'.");
      const t = matrixInit(transform);
      host.cvPathAdd(this[OBJ], path[OBJ], t[0], t[1], t[2], t[3], t[4], t[5]);
    }
  }
  defineMembers(Path2D, pathMembers('Path2D', (p) => -p[OBJ]));

  const contexts = new Map();
  class CanvasRenderingContext2D {
    constructor() { illegal(CTX2D); }
  }
  function ctxOf(c) { return c[CTX]; }
  function wordSetter(key, which) {
    const allowed = CANVAS_WORDS[key];
    return {
      get() { return this[CST][key === 'imageSmoothingQuality' ? 'quality' : key]; },
      set(v) {
        const s = String(v);
        if (!allowed.includes(s)) return;
        const st = this[CST];
        const k = key === 'imageSmoothingQuality' ? 'quality' : key;
        if (st[k] === s) return;
        if (host.cvWord(this[CTX], which, s)) st[k] = s;
      },
    };
  }
  function numSetter(key, which, ok) {
    return {
      get() { return this[CST][key]; },
      set(v) {
        const n = +v;
        if (!Number.isFinite(n) || !ok(n)) return;
        this[CST][key] = n;
        host.cvNum(this[CTX], which, n);
      },
    };
  }
  function styleSetter(key, which) {
    const raw = key + 'Raw';
    return {
      get() { return this[CST][key]; },
      set(v) {
        const st = this[CST];
        if (v instanceof CanvasGradient || v instanceof CanvasPattern) {
          host.cvStyleObj(this[CTX], which, v[OBJ]);
          st[key] = v;
          st[raw] = null;
          return;
        }
        const s = String(v);
        if (s === st[raw]) return;
        const got = host.cvStyle(this[CTX], which, s);
        if (got !== null) { st[key] = got; st[raw] = s; }
      },
    };
  }
  defineMembers(CanvasRenderingContext2D, Object.assign(pathMembers(CTX2D, ctxOf), {
    canvas: { get() { return this[CANVAS]; } },
    getContextAttributes() { return { alpha: !this[OPAQUE], colorSpace: 'srgb', desynchronized: false, willReadFrequently: false }; },
    save() { this[STACK].push(Object.assign({}, this[CST], { dash: this[CST].dash.slice() })); host.cvSave(this[CTX]); },
    restore() { const s = this[STACK].pop(); if (s === undefined) return; this[CST] = s; host.cvRestore(this[CTX]); },
    reset() { this[CST] = canvasState(); this[STACK] = []; host.cvReset(this[CTX]); },
    scale(x, y) { need(arguments, 2, 'scale', CTX2D); host.cvTransform(this[CTX], 4, +x, +y); },
    rotate(a) { need(arguments, 1, 'rotate', CTX2D); host.cvTransform(this[CTX], 5, +a); },
    translate(x, y) { need(arguments, 2, 'translate', CTX2D); host.cvTransform(this[CTX], 3, +x, +y); },
    transform(a, b, c, d, e, f) { need(arguments, 6, 'transform', CTX2D); host.cvTransform(this[CTX], 0, +a, +b, +c, +d, +e, +f); },
    setTransform(a, b, c, d, e, f) {
      if (arguments.length <= 1) { const t = matrixInit(a); host.cvTransform(this[CTX], 1, t[0], t[1], t[2], t[3], t[4], t[5]); return; }
      need(arguments, 6, 'setTransform', CTX2D);
      host.cvTransform(this[CTX], 1, +a, +b, +c, +d, +e, +f);
    },
    getTransform() { return new DOMMatrix(host.cvGetTransform(this[CTX])); },
    resetTransform() { host.cvTransform(this[CTX], 2); },
    globalAlpha: numSetter('alpha', 3, (n) => n >= 0 && n <= 1),
    globalCompositeOperation: {
      get() { return this[CST].gco; },
      set(v) { const s = String(v); if (s !== this[CST].gco && host.cvWord(this[CTX], 2, s)) this[CST].gco = s; },
    },
    imageSmoothingEnabled: {
      get() { return this[CST].smoothing; },
      set(v) { const b = !!v; if (b === this[CST].smoothing) return; this[CST].smoothing = b; host.cvNum(this[CTX], 7, b ? 1 : 0); },
    },
    imageSmoothingQuality: wordSetter('imageSmoothingQuality', 6),
    fillStyle: styleSetter('fill', 0),
    strokeStyle: styleSetter('stroke', 1),
    createLinearGradient(x0, y0, x1, y1) {
      need(arguments, 4, 'createLinearGradient', CTX2D);
      const v = [x0, y0, x1, y1].map((x) => finiteArg(x, 'createLinearGradient', CTX2D));
      return hostObject(CanvasGradient.prototype, host.cvGradient(this[CTX], 0, ...v));
    },
    createRadialGradient(x0, y0, r0, x1, y1, r1) {
      need(arguments, 6, 'createRadialGradient', CTX2D);
      const v = [x0, y0, r0, x1, y1, r1].map((x) => finiteArg(x, 'createRadialGradient', CTX2D));
      if (v[2] < 0 || v[5] < 0) throw new DOMException("Failed to execute 'createRadialGradient' on '" + CTX2D + "': The " + (v[2] < 0 ? 'r0' : 'r1') + ' provided is less than 0.', 'IndexSizeError');
      return hostObject(CanvasGradient.prototype, host.cvGradient(this[CTX], 1, ...v));
    },
    createConicGradient(a, x, y) {
      need(arguments, 3, 'createConicGradient', CTX2D);
      const v = [a, x, y].map((t) => finiteArg(t, 'createConicGradient', CTX2D));
      return hostObject(CanvasGradient.prototype, host.cvGradient(this[CTX], 2, ...v));
    },
    createPattern(image, repetition) {
      need(arguments, 2, 'createPattern', CTX2D);
      const id = imageSource(image, 'createPattern');
      const rep = repetition === null ? '' : String(repetition);
      const h = host.cvPattern(this[CTX], id, rep);
      if (h === -1) throw new DOMException("Failed to execute 'createPattern' on '" + CTX2D + "': The provided type ('" + rep + "') is not one of 'repeat', 'no-repeat', 'repeat-x', or 'repeat-y'.", 'SyntaxError');
      return h === 0 ? null : hostObject(CanvasPattern.prototype, h);
    },
    shadowOffsetX: numSetter('shadowX', 5, () => true),
    shadowOffsetY: numSetter('shadowY', 6, () => true),
    shadowBlur: numSetter('shadowBlur', 4, (n) => n >= 0),
    shadowColor: {
      get() { return this[CST].shadowColor; },
      set(v) { const got = host.cvStyle(this[CTX], 2, String(v)); if (got !== null) this[CST].shadowColor = got; },
    },
    clearRect(x, y, w, h) { need(arguments, 4, 'clearRect', CTX2D); host.cvRect(this[CTX], 2, +x, +y, +w, +h); },
    fillRect(x, y, w, h) { need(arguments, 4, 'fillRect', CTX2D); host.cvRect(this[CTX], 0, +x, +y, +w, +h); },
    strokeRect(x, y, w, h) { need(arguments, 4, 'strokeRect', CTX2D); host.cvRect(this[CTX], 1, +x, +y, +w, +h); },
    beginPath() { host.cvPath(this[CTX], 0); },
    fill(a, b) {
      if (a instanceof Path2D) host.cvDraw(this[CTX], 0, a[OBJ], fillRule(b, 'fill'));
      else host.cvDraw(this[CTX], 0, 0, fillRule(a, 'fill'));
    },
    stroke(path) {
      if (path instanceof Path2D) host.cvDraw(this[CTX], 1, path[OBJ], false);
      else host.cvDraw(this[CTX], 1, 0, false);
    },
    clip(a, b) {
      if (a instanceof Path2D) host.cvDraw(this[CTX], 2, a[OBJ], fillRule(b, 'clip'));
      else host.cvDraw(this[CTX], 2, 0, fillRule(a, 'clip'));
    },
    isPointInPath(a, b, c, d) {
      if (a instanceof Path2D) { need(arguments, 3, 'isPointInPath', CTX2D); return host.cvInPath(this[CTX], false, a[OBJ], +b, +c, fillRule(d, 'isPointInPath')); }
      need(arguments, 2, 'isPointInPath', CTX2D);
      return host.cvInPath(this[CTX], false, 0, +a, +b, fillRule(c, 'isPointInPath'));
    },
    isPointInStroke(a, b, c) {
      if (a instanceof Path2D) { need(arguments, 3, 'isPointInStroke', CTX2D); return host.cvInPath(this[CTX], true, a[OBJ], +b, +c, false); }
      need(arguments, 2, 'isPointInStroke', CTX2D);
      return host.cvInPath(this[CTX], true, 0, +a, +b, false);
    },
    fillText(text, x, y, maxWidth) { need(arguments, 3, 'fillText', CTX2D); drawText(this, false, text, x, y, maxWidth); },
    strokeText(text, x, y, maxWidth) { need(arguments, 3, 'strokeText', CTX2D); drawText(this, true, text, x, y, maxWidth); },
    measureText(text) {
      need(arguments, 1, 'measureText', CTX2D);
      const m = Object.create(TextMetrics.prototype);
      Object.defineProperty(m, TM, { value: host.cvMeasure(this[CTX], String(text)) });
      return m;
    },
    drawImage(image, a, b, c, d, e, f, g, h) {
      const n = arguments.length;
      if (n !== 3 && n !== 5 && n !== 9) throw new TypeError("Failed to execute 'drawImage' on '" + CTX2D + "': Valid arities are: [3, 5, 9], but " + n + ' arguments provided.');
      const id = imageSource(image, 'drawImage');
      host.cvDrawImage(this[CTX], id, n, +a, +b, +c, +d, +e, +f, +g, +h);
    },
    createImageData(a, b) {
      if (a instanceof ImageData) return new ImageData(a.width, a.height);
      need(arguments, 2, 'createImageData', CTX2D);
      const w = Math.abs(Math.trunc(+a)), h = Math.abs(Math.trunc(+b));
      if (!w || !h) throw new DOMException("Failed to execute 'createImageData' on '" + CTX2D + "': The source " + (!w ? 'width' : 'height') + ' is 0.', 'IndexSizeError');
      return new ImageData(w, h);
    },
    getImageData(sx, sy, sw, sh) {
      need(arguments, 4, 'getImageData', CTX2D);
      let x = Math.trunc(+sx) || 0, y = Math.trunc(+sy) || 0, w = Math.trunc(+sw) || 0, h = Math.trunc(+sh) || 0;
      if (w === 0 || h === 0) throw new DOMException("Failed to execute 'getImageData' on '" + CTX2D + "': The source " + (w === 0 ? 'width' : 'height') + ' is 0.', 'IndexSizeError');
      if (w < 0) { x += w; w = -w; }
      if (h < 0) { y += h; h = -h; }
      const img = new ImageData(w, h);
      host.cvGetImageData(this[CTX], x, y, w, h, img.data.buffer);
      return img;
    },
    putImageData(img, dx, dy, x, y, w, h) {
      need(arguments, 3, 'putImageData', CTX2D);
      if (!(img instanceof ImageData)) throw new TypeError("Failed to execute 'putImageData' on '" + CTX2D + "': parameter 1 is not of type 'ImageData'.");
      const dirty = arguments.length >= 7;
      host.cvPutImageData(this[CTX], img.data.buffer, img.width, img.height, Math.trunc(+dx) || 0, Math.trunc(+dy) || 0,
        dirty ? +x : 0, dirty ? +y : 0, dirty ? +w : img.width, dirty ? +h : img.height);
    },
    lineWidth: numSetter('lineWidth', 0, (n) => n > 0),
    lineCap: wordSetter('lineCap', 0),
    lineJoin: wordSetter('lineJoin', 1),
    miterLimit: numSetter('miterLimit', 1, (n) => n > 0),
    setLineDash(segments) {
      need(arguments, 1, 'setLineDash', CTX2D);
      const list = Array.from(segments, Number);
      for (const v of list) if (!Number.isFinite(v) || v < 0) return;
      const full = list.length % 2 === 1 ? list.concat(list) : list;
      this[CST].dash = full;
      host.cvLineDash(this[CTX], full);
    },
    getLineDash() { return this[CST].dash.slice(); },
    lineDashOffset: numSetter('dashOffset', 2, () => true),
    font: {
      get() { return this[CST].font; },
      set(v) {
        const s = String(v), st = this[CST];
        if (s === st.fontRaw || s === st.font) return;
        const got = host.cvWord(this[CTX], 7, s);
        if (got !== null) { st.font = got; st.fontRaw = s; }
      },
    },
    textAlign: wordSetter('textAlign', 3),
    textBaseline: wordSetter('textBaseline', 4),
    direction: wordSetter('direction', 5),
  }));
  function drawText(c, stroke, text, x, y, maxWidth) {
    let m = -1;
    if (maxWidth !== undefined) {
      m = +maxWidth;
      if (!(m > 0)) return;
      if (m === Infinity) m = -1;
    }
    host.cvText(c[CTX], stroke, String(text), +x, +y, m);
  }

  class HTMLCanvasElement extends HTMLElement { constructor() { illegal('HTMLCanvasElement'); super(); } }
  defineMembers(HTMLCanvasElement, {
    width: {
      get() { return host.cvSize(this[ID])[0]; },
      set(v) { host.cvSetSize(this[ID], 0, Number(v) >>> 0); resetMirror(this); },
    },
    height: {
      get() { return host.cvSize(this[ID])[1]; },
      set(v) { host.cvSetSize(this[ID], 1, Number(v) >>> 0); resetMirror(this); },
    },
    getContext(type, options) {
      need(arguments, 1, 'getContext', 'HTMLCanvasElement');
      if (String(type) !== '2d') return null;
      const opaque = options !== null && typeof options === 'object' && options.alpha === false;
      const h = host.cvGetContext(this[ID], opaque);
      if (!h) return null;
      let c = contexts.get(h);
      if (c) return c;
      c = Object.create(CanvasRenderingContext2D.prototype);
      Object.defineProperty(c, CTX, { value: h });
      Object.defineProperty(c, CANVAS, { value: this });
      Object.defineProperty(c, OPAQUE, { value: opaque });
      c[CST] = canvasState();
      c[STACK] = [];
      contexts.set(h, c);
      return c;
    },
    toDataURL(type, quality) {
      return host.cvToDataURL(this[ID], type === undefined ? 'image/png' : String(type).toLowerCase(), quality === undefined ? -1 : +quality);
    },
    // The callback gets a Blob-like object (size, type, arrayBuffer(),
    // text()): Blob itself is out of the DOM subset (NET).
    toBlob(callback, type, quality) {
      need(arguments, 1, 'toBlob', 'HTMLCanvasElement');
      if (typeof callback !== 'function') throw new TypeError("Failed to execute 'toBlob' on 'HTMLCanvasElement': The callback provided as parameter 1 is not a function.");
      const mime = type !== undefined && String(type).toLowerCase() === 'image/jpeg' ? 'image/jpeg' : 'image/png';
      const buf = host.cvEncode(this[ID], mime, quality === undefined ? -1 : +quality);
      const blob = buf === null ? null : Object.freeze({
        size: buf.byteLength, type: mime,
        arrayBuffer: () => Promise.resolve(buf.slice(0)),
        text: () => Promise.resolve(String.fromCharCode(...new Uint8Array(buf))),
      });
      setTimer(() => callback(blob), 0, [], false);
    },
  });
  // Setting a canvas's width or height resets its context's state too.
  function resetMirror(el) {
    for (const c of contexts.values()) if (c[CANVAS] === el) { c[CST] = canvasState(); c[STACK] = []; }
  }

  const HTML_INTERFACES = {
    form: HTMLFormElement, input: HTMLInputElement, textarea: HTMLTextAreaElement, select: HTMLSelectElement,
    option: HTMLOptionElement, optgroup: HTMLOptGroupElement, button: HTMLButtonElement, label: HTMLLabelElement,
    fieldset: HTMLFieldSetElement, legend: HTMLLegendElement, output: HTMLOutputElement, progress: HTMLProgressElement,
    meter: HTMLMeterElement, canvas: HTMLCanvasElement,
  };

  defineMembers(HTMLFormElement, {
    elements: { get() { return collection(HTMLFormControlsCollection.prototype, wrapAll(host.fElements(this[ID]))); } },
    length: { get() { return host.fElements(this[ID]).length; } },
    name: reflect.str('name'),
    // As written (nothing is loaded: the host gets the submission).
    action: reflect.str('action'),
    method: reflect.enumerated('method', METHODS, 'get', 'get'),
    enctype: reflect.enumerated('enctype', ENCTYPES, ENCTYPES[0], ENCTYPES[0]),
    target: reflect.str('target'),
    noValidate: reflect.bool('novalidate'),
    // No validation, no `submit` event (HTML).
    submit() { host.fSubmit(this[ID]); },
    // Validation, `submit` (a SubmitEvent with the submitter), then the host.
    requestSubmit(submitter) { host.fRequestSubmit(this[ID], submitter == null ? 0 : idOf(submitter, 'requestSubmit')); },
    reset() { host.fReset(this[ID]); },
    checkValidity() { return host.fCheckValidity(this[ID], false); },
    reportValidity() { return host.fCheckValidity(this[ID], true); },
  });

  defineMembers(HTMLInputElement, Object.assign({}, COMMON, SELECTION_API, VALIDATION, FORM_ACTION, {
    type: { get() { return host.fType(this[ID]); }, set(v) { host.setAttr(this[ID], 'type', String(v)); } },
    value: VALUE,
    defaultValue: DEFAULT_VALUE,
    checked: { get() { return host.fBool(this[ID], 0); }, set(v) { host.fSetBool(this[ID], 0, !!v); } },
    defaultChecked: reflect.bool('checked'),
    indeterminate: { get() { return host.fBool(this[ID], 1); }, set(v) { host.fSetBool(this[ID], 1, !!v); } },
    readOnly: reflect.bool('readonly'),
    required: reflect.bool('required'),
    placeholder: reflect.str('placeholder'),
    maxLength: reflect.num('maxlength', -1, 0),
    minLength: reflect.num('minlength', -1, 0),
    min: reflect.str('min'),
    max: reflect.str('max'),
    step: reflect.str('step'),
    size: reflect.num('size', 20, 1),
    pattern: reflect.str('pattern'),
    multiple: reflect.bool('multiple'),
    alt: reflect.str('alt'),
    // A hidden input has no labels (null).
    labels: { get() { return host.fType(this[ID]) === 'hidden' ? null : wrapAll(host.fLabels(this[ID])); } },
    // NaN when the value is not a number (or the type has none).
    valueAsNumber: {
      get() { return host.fNumber(this[ID]); },
      set(v) {
        v = Number(v);
        if (v === Infinity || v === -Infinity) throw new TypeError('valueAsNumber: the value is not finite');
        host.fSetNumber(this[ID], v);
      },
    },
    stepUp(n) { host.fStep(this[ID], n === undefined ? 1 : Number(n) | 0); },
    stepDown(n) { host.fStep(this[ID], -(n === undefined ? 1 : Number(n) | 0)); },
  }));

  defineMembers(HTMLTextAreaElement, Object.assign({}, COMMON, SELECTION_API, VALIDATION, {
    type: TYPE,
    value: VALUE,
    defaultValue: DEFAULT_VALUE,
    textLength: { get() { return host.fValue(this[ID]).length; } },
    rows: reflect.num('rows', 2, 1),
    cols: reflect.num('cols', 20, 1),
    wrap: reflect.str('wrap'),
    readOnly: reflect.bool('readonly'),
    required: reflect.bool('required'),
    placeholder: reflect.str('placeholder'),
    maxLength: reflect.num('maxlength', -1, 0),
    minLength: reflect.num('minlength', -1, 0),
  }));

  defineMembers(HTMLSelectElement, Object.assign({}, COMMON, VALIDATION, {
    type: TYPE,
    value: VALUE,
    multiple: reflect.bool('multiple'),
    size: reflect.num('size', 0, 0),
    required: reflect.bool('required'),
    options: { get() { return collection(HTMLOptionsCollection.prototype, wrapAll(host.fOptions(this[ID])), this[ID]); } },
    selectedOptions: { get() { return collection(HTMLCollection.prototype, wrapAll(host.fSelectedOptions(this[ID]))); } },
    selectedIndex: { get() { return host.fIndex(this[ID]); }, set(v) { host.fSetIndex(this[ID], Number(v) | 0); } },
    length: { get() { return host.fOptions(this[ID]).length; } },
    item(i) { return this.options.item(i); },
    namedItem(name) { return this.options.namedItem(name); },
    // add(option or optgroup, before: an element, an index, or null).
    add(el, before) {
      if (!(el instanceof HTMLOptionElement || el instanceof HTMLOptGroupElement)) throw new TypeError("add: parameter 1 is not of type 'HTMLOptionElement' or 'HTMLOptGroupElement'");
      let ref = null;
      if (typeof before === 'number') ref = this.options[before] || null;
      else if (before != null) ref = before;
      if (ref === null) { this.appendChild(el); return; }
      if (!(ref instanceof Element) || !this.contains(ref)) throw new DOMException('The node before which the new node is to be inserted is not a descendant of this select.', 'NotFoundError');
      ref.parentNode.insertBefore(el, ref);
    },
    // remove(index): that option; remove(): the select itself (ChildNode).
    remove(index) {
      if (arguments.length === 0) { host.remove(this[ID]); return; }
      const o = this.options[Number(index) | 0];
      if (o) o.remove();
    },
  }));

  // The select an option is in (through an optgroup), or null.
  function selectOf(opt) {
    let p = opt.parentElement;
    if (p instanceof HTMLOptGroupElement) p = p.parentElement;
    return p instanceof HTMLSelectElement ? p : null;
  }
  defineMembers(HTMLOptionElement, {
    value: VALUE,
    // The text, ASCII whitespace stripped and collapsed.
    text: { get() { return splitWs(host.getText(this[ID])).join(' '); }, set(v) { host.setText(this[ID], String(v)); } },
    label: {
      get() { const l = host.getAttr(this[ID], 'label'); return l !== null ? l : this.text; },
      set(v) { host.setAttr(this[ID], 'label', String(v)); },
    },
    selected: { get() { return host.fBool(this[ID], 2); }, set(v) { host.fSetBool(this[ID], 2, !!v); } },
    defaultSelected: reflect.bool('selected'),
    disabled: reflect.bool('disabled'),
    index: { get() { return host.fIndex(this[ID]); } },
    form: { get() { const s = selectOf(this); return s ? s.form : null; } },
  });
  defineMembers(HTMLOptGroupElement, { label: reflect.str('label'), disabled: reflect.bool('disabled') });

  defineMembers(HTMLButtonElement, Object.assign({}, COMMON, FORM_ACTION, VALIDATION, {
    type: { get() { return host.fType(this[ID]); }, set(v) { host.setAttr(this[ID], 'type', String(v)); } },
    value: VALUE,
  }));

  defineMembers(HTMLLabelElement, {
    htmlFor: reflect.str('for'),
    control: { get() { return wrap(host.fLabelControl(this[ID])); } },
    form: { get() { const c = this.control; return c && 'form' in c ? c.form : null; } },
  });

  defineMembers(HTMLFieldSetElement, Object.assign({}, VALIDATION, {
    disabled: reflect.bool('disabled'),
    name: reflect.str('name'),
    form: FORM_OWNER,
    elements: { get() { return collection(HTMLCollection.prototype, wrapAll(host.fElements(this[ID]))); } },
    type: TYPE,
  }));

  defineMembers(HTMLLegendElement, {
    form: { get() { const p = this.parentElement; return p instanceof HTMLFieldSetElement ? p.form : null; } },
  });

  const FOR_LIST = Symbol('htmlFor');
  defineMembers(HTMLOutputElement, Object.assign({}, VALIDATION, {
    value: VALUE,
    defaultValue: DEFAULT_VALUE,
    htmlFor: {
      get() {
        let l = this[FOR_LIST];
        if (!l) { l = tokenList(this[ID], 'for'); Object.defineProperty(this, FOR_LIST, { value: l }); }
        return l;
      },
      set(v) { host.setAttr(this[ID], 'for', String(v)); },
    },
    name: reflect.str('name'),
    form: FORM_OWNER,
    labels: LABELS,
    type: TYPE,
  }));

  // <progress> and <meter> (HTML §4.10.13, §4.10.14): numbers from the
  // attributes, with HTML's defaults and clamping.
  function floatAttr(el, a, def) { const v = htmlFloat(host.getAttr(el[ID], a)); return v === null ? def : v; }
  function progressMax(el) { const m = floatAttr(el, 'max', 1); return m > 0 ? m : 1; }
  function setFloatAttr(el, a, v) {
    v = Number(v);
    if (!Number.isFinite(v)) throw new TypeError("The provided double value is non-finite.");
    host.setAttr(el[ID], a, String(v));
  }
  defineMembers(HTMLProgressElement, {
    value: {
      get() { const v = floatAttr(this, 'value', 0); return v < 0 ? 0 : Math.min(v, progressMax(this)); },
      set(v) { setFloatAttr(this, 'value', v); },
    },
    max: { get() { return progressMax(this); }, set(v) { if (Number(v) > 0) setFloatAttr(this, 'max', v); } },
    // -1 when indeterminate (no value attribute).
    position: { get() { return host.hasAttr(this[ID], 'value') ? this.value / progressMax(this) : -1; } },
    labels: LABELS,
  });
  function meterOf(el) {
    const clamp = (v, lo, hi) => Math.min(Math.max(v, lo), hi);
    const min = floatAttr(el, 'min', 0);
    const max = Math.max(floatAttr(el, 'max', 1), min);
    const low = clamp(floatAttr(el, 'low', min), min, max);
    const high = clamp(floatAttr(el, 'high', max), low, max);
    return {
      min, max, low, high,
      value: clamp(floatAttr(el, 'value', 0), min, max),
      optimum: clamp(floatAttr(el, 'optimum', (min + max) / 2), min, max),
    };
  }
  const METER = { labels: LABELS };
  for (const k of ['value', 'min', 'max', 'low', 'high', 'optimum']) {
    METER[k] = { get() { return meterOf(this)[k]; }, set(v) { setFloatAttr(this, k, v); } };
  }
  defineMembers(HTMLMeterElement, METER);

  // `new Option(text, value, defaultSelected, selected)` (HTML legacy factory).
  function Option(text, value, defaultSelected, selected) {
    if (new.target === undefined) throw new TypeError("Failed to construct 'Option': Please use the 'new' operator.");
    const o = document.createElement('option');
    if (text !== undefined && String(text) !== '') o.appendChild(document.createTextNode(String(text)));
    if (value !== undefined) o.setAttribute('value', String(value));
    if (defaultSelected) o.setAttribute('selected', '');
    o.selected = !!selected;
    return o;
  }
  Object.defineProperty(Option, 'prototype', { value: HTMLOptionElement.prototype });

  // FormData (XHR §4.3): string entries; from a form, its form data set
  // (dom/: "name US value RS …").
  const FD = Symbol('entries');
  const US = String.fromCharCode(31), RS = String.fromCharCode(30);
  class FormData {
    constructor(form, submitter) {
      this[FD] = [];
      if (form === undefined) return;
      if (!(form instanceof HTMLFormElement)) throw new TypeError("FormData: parameter 1 is not of type 'HTMLFormElement'.");
      let sid = 0;
      if (submitter != null) {
        const button = (submitter instanceof HTMLButtonElement || submitter instanceof HTMLInputElement) && (submitter.type === 'submit' || submitter.type === 'image');
        if (!button) throw new TypeError('FormData: the submitter is not a submit button.');
        if (submitter.form !== form) throw new DOMException("The specified element is not owned by this form element.", 'NotFoundError');
        sid = submitter[ID];
      }
      for (const rec of host.fFormData(form[ID], sid).split(RS)) {
        if (rec === '') continue;
        const i = rec.indexOf(US);
        this[FD].push([rec.slice(0, i), rec.slice(i + 1)]);
      }
    }
    append(name, value) {
      if (arguments.length < 2) throw new TypeError('FormData.append: 2 arguments required');
      this[FD].push([String(name), String(value)]);
    }
    delete(name) { name = String(name); this[FD] = this[FD].filter(e => e[0] !== name); }
    get(name) { name = String(name); const e = this[FD].find(x => x[0] === name); return e ? e[1] : null; }
    getAll(name) { name = String(name); return this[FD].filter(e => e[0] === name).map(e => e[1]); }
    has(name) { name = String(name); return this[FD].some(e => e[0] === name); }
    set(name, value) {
      if (arguments.length < 2) throw new TypeError('FormData.set: 2 arguments required');
      name = String(name);
      const entry = [name, String(value)];
      const l = this[FD], i = l.findIndex(e => e[0] === name);
      if (i < 0) { l.push(entry); return; }
      l[i] = entry;
      this[FD] = l.filter((e, k) => k <= i || e[0] !== name);
    }
    entries() { return this[FD].map(e => [e[0], e[1]])[Symbol.iterator](); }
    keys() { return this[FD].map(e => e[0])[Symbol.iterator](); }
    values() { return this[FD].map(e => e[1])[Symbol.iterator](); }
    forEach(cb, thisArg) {
      if (typeof cb !== 'function') throw new TypeError('FormData.forEach: the callback is not a function');
      for (const e of this[FD].slice()) cb.call(thisArg, e[1], e[0], this);
    }
    [Symbol.iterator]() { return this.entries(); }
  }

  // ── location: read-only ─────────────────────────────────────────────────
  function readOnly(name) { out('location.' + name + ' (setter)', NAV); }
  const hashText = pageHash === '' ? '' : pageHash.startsWith('#') ? pageHash : '#' + pageHash;
  class Location {
    constructor() { illegal('Location'); }
    get href() { return pagePath + hashText; }
    set href(v) { readOnly('href'); }
    get pathname() { return pagePath; }
    set pathname(v) { readOnly('pathname'); }
    get hash() { return hashText; }
    set hash(v) { readOnly('hash'); }
    get search() { return ''; }
    set search(v) { readOnly('search'); }
    get host() { return ''; }
    set host(v) { readOnly('host'); }
    toString() { return this.href; }
  }
  const location = Object.create(Location.prototype);

  class Document extends Node {
    constructor() { illegal('Document'); super(); }
    get readyState() { return host.readyState(); }
    get documentElement() { return wrap(host.documentElement()); }
    get body() { return wrap(host.body()); }
    getElementById(id) { return wrap(host.byId(String(id))); }
    getElementsByTagName(t) { return wrapAll(host.byTag(this[ID], String(t))); }
    createElement(t) { return wrap(host.createElement(String(t))); }
    createTextNode(d) { return wrap(host.createText(String(d))); }
    querySelector(s) { return wrap(host.query(this[ID], String(s))); }
    querySelectorAll(s) { return wrapAll(host.queryAll(this[ID], String(s))); }
    get head() { return wrap(host.head()); }
    get location() { return location; }
    get scrollingElement() { return wrap(host.documentElement()); }
    // The focused element, else <body> (null when there is none).
    get activeElement() { return wrap(host.activeElement()); }
    // The page cannot see the host window's focus: a page that runs has it.
    hasFocus() { return true; }
    get forms() { return collection(HTMLCollection.prototype, wrapAll(host.fForms())); }
    get onscroll() { return getHandler(this, 'scroll'); }
    set onscroll(v) { setHandler(this, 'scroll', v); }
    // contenteditable (FORMS.md): the selection and the editing commands.
    getSelection() { return selection; }
    execCommand(name, showUi, value) { return host.execCommand(String(name), value === undefined ? '' : String(value)); }
    queryCommandState(name) { return host.queryCommand(String(name), 0); }
    queryCommandEnabled(name) { return host.queryCommand(String(name), 1); }
    queryCommandSupported(name) { return host.queryCommand(String(name), 2); }
    createRange() { return new Range(); }
  }

  // ── Selection and Range (FORMS.md "contenteditable") ────────────────────
  // A Range is a static pair of boundary points (not updated by later
  // mutations); offsets are UTF-16 code units. The one Selection reads and
  // writes editing/'s selection through the host.
  const RG = Symbol('range');
  function point(node, offset, what) {
    const id = idOf(node, what);
    if (host.nodeType(id) === 10) throw new DOMException('The node is a doctype.', 'InvalidNodeTypeError');
    const o = Number(offset) >>> 0;
    const len = host.nodeLength(id);
    if (o > len) throw new DOMException('The offset ' + o + ' is larger than the node' + "'" + 's length (' + len + ').', 'IndexSizeError');
    return [id, o];
  }
  function parentPoint(node, after, what) {
    const id = idOf(node, what);
    const p = host.nav(id, 0);
    if (!p) throw new DOMException('the node has no parent', 'InvalidNodeTypeError');
    return [p, host.nodeIndex(id) + (after ? 1 : 0)];
  }
  class Range {
    constructor() { const d = host.documentNode(); Object.defineProperty(this, RG, { value: { sc: d, so: 0, ec: d, eo: 0 } }); }
    get startContainer() { return wrap(this[RG].sc); }
    get startOffset() { return this[RG].so; }
    get endContainer() { return wrap(this[RG].ec); }
    get endOffset() { return this[RG].eo; }
    get collapsed() { const r = this[RG]; return r.sc === r.ec && r.so === r.eo; }
    get commonAncestorContainer() {
      const r = this[RG];
      let a = r.sc;
      while (a && !host.contains(a, r.ec)) a = host.nav(a, 0);
      return wrap(a);
    }
    setStart(node, offset) { const p = point(node, offset, 'setStart'); this[RG].sc = p[0]; this[RG].so = p[1]; fixEnd(this[RG], true); }
    setEnd(node, offset) { const p = point(node, offset, 'setEnd'); this[RG].ec = p[0]; this[RG].eo = p[1]; fixEnd(this[RG], false); }
    setStartBefore(node) { const p = parentPoint(node, false, 'setStartBefore'); this.setStart(wrap(p[0]), p[1]); }
    setStartAfter(node) { const p = parentPoint(node, true, 'setStartAfter'); this.setStart(wrap(p[0]), p[1]); }
    setEndBefore(node) { const p = parentPoint(node, false, 'setEndBefore'); this.setEnd(wrap(p[0]), p[1]); }
    setEndAfter(node) { const p = parentPoint(node, true, 'setEndAfter'); this.setEnd(wrap(p[0]), p[1]); }
    collapse(toStart) {
      const r = this[RG];
      if (toStart) { r.ec = r.sc; r.eo = r.so; } else { r.sc = r.ec; r.so = r.eo; }
    }
    selectNode(node) {
      const p = parentPoint(node, false, 'selectNode');
      const r = this[RG];
      r.sc = p[0]; r.so = p[1]; r.ec = p[0]; r.eo = p[1] + 1;
    }
    selectNodeContents(node) {
      const p = point(node, 0, 'selectNodeContents');
      const r = this[RG];
      r.sc = p[0]; r.so = 0; r.ec = p[0]; r.eo = host.nodeLength(p[0]);
    }
    cloneRange() { const c = new Range(); Object.assign(c[RG], this[RG]); return c; }
    toString() { const r = this[RG]; return host.rangeText(r.sc, r.so, r.ec, r.eo); }
  }
  // After setting one end: the other follows when the range would be backwards.
  function fixEnd(r, startMoved) {
    if (host.cmpPoints(r.sc, r.so, r.ec, r.eo) <= 0) return;
    if (startMoved) { r.ec = r.sc; r.eo = r.so; } else { r.sc = r.ec; r.so = r.eo; }
  }
  function selSet(a, ao, f, fo) {
    const c = host.selSet(a, ao, f, fo);
    if (c === 1) throw new DOMException('The offset is larger than the node' + "'" + 's length.', 'IndexSizeError');
    if (c === 2) throw new DOMException('The node is not a boundary point.', 'InvalidNodeTypeError');
  }
  function noSelection(what) {
    if (!host.selGet()[4]) throw new DOMException(what + ': there is no selection', 'InvalidStateError');
  }
  class Selection {
    constructor() { illegal('Selection'); }
    get anchorNode() { const s = host.selGet(); return s[4] ? wrap(s[0]) : null; }
    get anchorOffset() { const s = host.selGet(); return s[4] ? s[1] : 0; }
    get focusNode() { const s = host.selGet(); return s[4] ? wrap(s[2]) : null; }
    get focusOffset() { const s = host.selGet(); return s[4] ? s[3] : 0; }
    get isCollapsed() { const s = host.selGet(); return !s[4] || (s[0] === s[2] && s[1] === s[3]); }
    get rangeCount() { return host.selGet()[4] ? 1 : 0; }
    get type() { const s = host.selGet(); return !s[4] ? 'None' : (s[0] === s[2] && s[1] === s[3]) ? 'Caret' : 'Range'; }
    getRangeAt(i) {
      const s = host.selGet();
      if (!s[4] || Number(i) !== 0) throw new DOMException('The index is not in the allowed range.', 'IndexSizeError');
      const r = new Range();
      const back = host.cmpPoints(s[0], s[1], s[2], s[3]) > 0;
      Object.assign(r[RG], back ? { sc: s[2], so: s[3], ec: s[0], eo: s[1] } : { sc: s[0], so: s[1], ec: s[2], eo: s[3] });
      return r;
    }
    collapse(node, offset) {
      if (node === null) { host.selClear(); return; }
      const p = point(node, offset === undefined ? 0 : offset, 'collapse');
      selSet(p[0], p[1], p[0], p[1]);
    }
    collapseToStart() { noSelection('collapseToStart'); const r = this.getRangeAt(0)[RG]; selSet(r.sc, r.so, r.sc, r.so); }
    collapseToEnd() { noSelection('collapseToEnd'); const r = this.getRangeAt(0)[RG]; selSet(r.ec, r.eo, r.ec, r.eo); }
    extend(node, offset) {
      noSelection('extend');
      const s = host.selGet();
      const p = point(node, offset === undefined ? 0 : offset, 'extend');
      selSet(s[0], s[1], p[0], p[1]);
    }
    setBaseAndExtent(an, ao, fn, fo) {
      const a = point(an, ao, 'setBaseAndExtent');
      const f = point(fn, fo, 'setBaseAndExtent');
      selSet(a[0], a[1], f[0], f[1]);
    }
    selectAllChildren(node) {
      const p = point(node, 0, 'selectAllChildren');
      selSet(p[0], 0, p[0], host.nodeLength(p[0]));
    }
    removeAllRanges() { host.selClear(); }
    addRange(range) {
      if (!(range instanceof Range)) throw new TypeError('addRange: the argument is not a Range');
      if (host.selGet()[4]) return;
      const r = range[RG];
      selSet(r.sc, r.so, r.ec, r.eo);
    }
    containsNode(node, partial) { return host.selContains(idOf(node, 'containsNode'), !!partial); }
    toString() { return host.selText(); }
  }
  const selection = Object.create(Selection.prototype);

  class Window extends EventTarget {
    constructor() { illegal('Window'); super(); }
  }
  Object.setPrototypeOf(globalThis, Window.prototype);
  Object.defineProperty(globalThis, ID, { value: WINDOW_ID });

  // ── the subset's edge: a guard per interface ───────────────────────────
  // A Proxy stands in the prototype chain *for* the next prototype: lookups
  // that miss the interface's own members reach it; a known-but-out name is
  // reported and reads as undefined; anything else is looked up further on.
  // getPrototypeOf answers the next prototype so instanceof still works.
  function guard(proto, iface, table) {
    const tail = Object.getPrototypeOf(proto);
    Object.setPrototypeOf(proto, new Proxy(tail, {
      getPrototypeOf() { return tail; },
      get(t, k, r) {
        if (typeof k === 'string' && Object.hasOwn(table, k)) { out(iface + '.' + k, table[k]); return undefined; }
        return Reflect.get(t, k, r);
      },
      set(t, k, v, r) {
        if (typeof k === 'string' && Object.hasOwn(table, k)) out(iface + '.' + k, table[k]);
        return Reflect.set(t, k, v, r);
      },
    }));
  }
  // How a JS0301 names an interface's member: `element.innerHTML`.
  const LABEL = {
    EventTarget: 'eventTarget', Event: 'event', Node: 'node', Element: 'element', Text: 'text', Document: 'document', DOMTokenList: 'classList',
    DOMRect: 'rect', CSSStyleDeclaration: 'style', Location: 'location', Console: 'console',
    UIEvent: 'event', KeyboardEvent: 'keyboardEvent', MouseEvent: 'mouseEvent', PointerEvent: 'pointerEvent', WheelEvent: 'wheelEvent', FocusEvent: 'focusEvent',
    InputEvent: 'inputEvent', SubmitEvent: 'submitEvent', AnimationEvent: 'animationEvent', TransitionEvent: 'transitionEvent', HTMLElement: 'element', HTMLFormElement: 'form', HTMLInputElement: 'input',
    HTMLTextAreaElement: 'textarea', HTMLSelectElement: 'select', HTMLOptionElement: 'option', HTMLOptGroupElement: 'optgroup',
    HTMLButtonElement: 'button', HTMLLabelElement: 'label', HTMLFieldSetElement: 'fieldset', HTMLLegendElement: 'legend',
    HTMLOutputElement: 'output', HTMLProgressElement: 'progress', HTMLMeterElement: 'meter', HTMLCollection: 'collection',
    HTMLFormControlsCollection: 'form.elements', HTMLOptionsCollection: 'select.options', RadioNodeList: 'radioNodeList',
    ValidityState: 'validity', FormData: 'formData', Selection: 'selection', Range: 'range',
    HTMLCanvasElement: 'canvas', CanvasRenderingContext2D: 'ctx', CanvasGradient: 'gradient', CanvasPattern: 'pattern', Path2D: 'path',
    ImageData: 'imageData', TextMetrics: 'metrics', DOMMatrix: 'matrix',
  };
  const CLASSES = {
    EventTarget, Event, Node, Element, Text, Document, DOMTokenList, DOMRect, CSSStyleDeclaration, Location, Console,
    UIEvent, KeyboardEvent, MouseEvent, PointerEvent, WheelEvent, FocusEvent, InputEvent, SubmitEvent, AnimationEvent, TransitionEvent, HTMLElement, HTMLFormElement,
    HTMLInputElement, HTMLTextAreaElement, HTMLSelectElement, HTMLOptionElement, HTMLOptGroupElement, HTMLButtonElement,
    HTMLLabelElement, HTMLFieldSetElement, HTMLLegendElement, HTMLOutputElement, HTMLProgressElement, HTMLMeterElement,
    HTMLCollection, HTMLFormControlsCollection, HTMLOptionsCollection, RadioNodeList, ValidityState, FormData,
    Selection, Range, HTMLCanvasElement, CanvasRenderingContext2D, CanvasGradient, CanvasPattern, Path2D, ImageData, TextMetrics, DOMMatrix,
  };
  const drift = [];
  for (const iface of Object.keys(SUBSET)) {
    const row = SUBSET[iface];
    const proto = CLASSES[iface].prototype;
    const want = new Set([...(row.v1 || []), ...(row.v2 || []), ...(row.v3 || []), ...(row.forms || []), ...(row.editing || []), ...(row.mouse || []), ...(row.canvas || []), ...(row.extra || [])]);
    const have = Object.getOwnPropertyNames(proto).filter(n => n !== 'constructor');
    for (const n of have) if (!want.has(n)) drift.push(iface + '.' + n + ' is built but not in the subset table');
    for (const n of want) if (!have.includes(n)) drift.push(iface + '.' + n + ' is in the subset table but not built');
    for (const n of Object.keys(row.out)) if (want.has(n)) drift.push(iface + '.' + n + ' is both in and out');
    if (Object.keys(row.out).length > 0) guard(proto, LABEL[iface], row.out);
  }
  if (drift.length) throw new Error('DOM subset table drift: ' + drift.join('; '));

  // ── timers and frames on the host's clock ───────────────────────────────
  const timers = new Map();
  function setTimer(fn, ms, args, repeat) {
    if (typeof fn !== 'function') {
      out(repeat ? 'setInterval(string)' : 'setTimeout(string)', 'a timer takes a function; evaluating a string is out of the DOM subset');
      return 0;
    }
    const id = host.setTimer(Number(ms) || 0, repeat);
    timers.set(id, { fn, args, repeat });
    return id;
  }
  function clearTimer(id) {
    id = Number(id) | 0;
    if (timers.delete(id)) host.clearTimer(id);
  }
  const rafs = new Map();
  let rafNext = 1;
  let running = [];

  const document = wrap(host.documentNode());
  const performance = { now: () => host.now() };
  const globals = {
    window: globalThis, self: globalThis, document, console, performance, reportError,
    setTimeout: (fn, ms, ...args) => setTimer(fn, ms, args, false),
    setInterval: (fn, ms, ...args) => setTimer(fn, ms, args, true),
    clearTimeout: clearTimer,
    clearInterval: clearTimer,
    queueMicrotask: fn => {
      if (typeof fn !== 'function') throw new TypeError('queueMicrotask: the argument is not a function');
      Promise.resolve().then(() => within(fn, () => { try { fn(); } catch (e) { reportError(e); } }));
    },
    requestAnimationFrame: fn => {
      if (typeof fn !== 'function') throw new TypeError('requestAnimationFrame: the argument is not a function');
      const id = rafNext++;
      rafs.set(id, fn);
      return id;
    },
    cancelAnimationFrame: id => { rafs.delete(Number(id) | 0); },
    getComputedStyle,
    scrollTo: (...args) => { const p = scrollArgs(args, [viewportAt(2), viewportAt(3)], false); host.windowScroll(p[0], p[1]); },
    scroll: (...args) => { const p = scrollArgs(args, [viewportAt(2), viewportAt(3)], false); host.windowScroll(p[0], p[1]); },
    scrollBy: (...args) => { const p = scrollArgs(args, [viewportAt(2), viewportAt(3)], true); host.windowScroll(p[0], p[1]); },
    EventTarget, Event, Node, Element, Text, Document, DOMTokenList, CSSStyleDeclaration, DOMRect, Location, Window, DOMException,
    UIEvent, KeyboardEvent, MouseEvent, PointerEvent, WheelEvent, FocusEvent, InputEvent, SubmitEvent, AnimationEvent, TransitionEvent, HTMLElement, HTMLFormElement,
    HTMLInputElement, HTMLTextAreaElement, HTMLSelectElement, HTMLOptionElement, HTMLOptGroupElement, HTMLButtonElement,
    HTMLLabelElement, HTMLFieldSetElement, HTMLLegendElement, HTMLOutputElement, HTMLProgressElement, HTMLMeterElement,
    HTMLCollection, HTMLFormControlsCollection, HTMLOptionsCollection, RadioNodeList, ValidityState, FormData, Option,
    getSelection: () => selection, Selection, Range,
    HTMLCanvasElement, CanvasRenderingContext2D, CanvasGradient, CanvasPattern, Path2D, ImageData, TextMetrics, DOMMatrix,
  };
  // Defined, not assigned: the engine's own `performance` (a real clock) and
  // any other built-in of the same name are replaced by the host's.
  for (const name of Object.keys(globals)) {
    Object.defineProperty(globalThis, name, { value: globals[name], writable: true, configurable: true, enumerable: false });
  }
  Object.defineProperty(globalThis, 'location', {
    get() { return location; },
    set(v) { out('location (setter)', NAV); },
    configurable: true, enumerable: false,
  });
  // The viewport (read-only here: the host scrolls; an assignment shadows
  // the getter, as in a browser).
  const VIEWPORT = { innerWidth: 0, innerHeight: 1, scrollX: 2, scrollY: 3, pageXOffset: 2, pageYOffset: 3 };
  for (const name of Object.keys(VIEWPORT)) {
    const i = VIEWPORT[name];
    Object.defineProperty(globalThis, name, {
      get() { return viewportAt(i); },
      set(v) { Object.defineProperty(globalThis, name, { value: v, writable: true, configurable: true }); },
      configurable: true, enumerable: false,
    });
  }
  // window.devicePixelRatio: the host's device scale (an assignment shadows it).
  Object.defineProperty(globalThis, 'devicePixelRatio', {
    get() { return host.cvDpr(); },
    set(v) { Object.defineProperty(globalThis, 'devicePixelRatio', { value: v, writable: true, configurable: true }); },
    configurable: true, enumerable: false,
  });
  Object.defineProperty(globalThis, 'onscroll', {
    get() { return getHandler(globalThis, 'scroll'); },
    set(v) { setHandler(globalThis, 'scroll', v); },
    configurable: true, enumerable: false,
  });
  for (const name of Object.keys(GLOBALS.out)) {
    const why = GLOBALS.out[name];
    Object.defineProperty(globalThis, name, {
      get() { out(name, why); return undefined; },
      set(v) { Object.defineProperty(globalThis, name, { value: v, writable: true, configurable: true }); },
      configurable: true, enumerable: false,
    });
  }
  for (const name of [...GLOBALS.v1, ...GLOBALS.v3, ...GLOBALS.forms, ...GLOBALS.editing, ...GLOBALS.mouse, ...GLOBALS.canvas, ...GLOBALS.extra]) {
    if (!Object.hasOwn(globalThis, name)) throw new Error('DOM subset table drift: global ' + name + ' is not built');
  }

  // ── which callback a task is running (JS0401's place) ──────────────────
  // `api.callback` is the page function a timer, frame callback, listener or
  // promise reaction is running. A stopped task (uncatchable) never leaves
  // `within`, so the Dado side finds the callback it stopped in, and reports
  // JS0401 at its definition (fileName/lineNumber/columnNumber).
  function within(fn, run) {
    const prev = api.callback;
    api.callback = fn;
    try { return run(); } finally { api.callback = prev; }
  }
  // Promise reactions record their callback too (await continuations do not
  // go through `then`: those fall back to the engine's stack).
  const promiseThen = Promise.prototype.then;
  function reaction(f) { return typeof f === 'function' ? function (v) { return within(f, () => f(v)); } : f; }
  Object.defineProperty(Promise.prototype, 'then', {
    value: function then(onFulfilled, onRejected) { return promiseThen.call(this, reaction(onFulfilled), reaction(onRejected)); },
    writable: true, configurable: true, enumerable: false,
  });

  // ── what the Dado side drives ───────────────────────────────────────────
  const api = {
    callback: null,
    // dom/ called listener `key` for event `id`; answers false when it threw
    // (reported here, as HTML's "report the exception").
    listener(key, id) {
      const rec = listeners.get(key);
      if (!rec) return true;
      if (rec.internal) { rec.fn(); return true; }
      if (rec.once) drop(rec);
      const ev = eventFor(id);
      let ok = true;
      ev[PASSIVE] = rec.passive;
      try {
        const fn = rec.fn;
        if (typeof fn === 'function') within(fn, () => fn.call(rec.target, ev));
        else {
          const h = fn.handleEvent;
          if (typeof h !== 'function') throw new TypeError('the listener has no handleEvent method');
          within(h, () => h.call(fn, ev));
        }
      } catch (e) {
        reportError(e);
        ok = false;
      }
      ev[PASSIVE] = false;
      if (ev[HOSTEV] && ev[EV]) ev[F].prevented = host.evGet(id, 6);
      return ok;
    },
    // A dom/ failure as the exception a page script sees.
    domError(code, message) { return domError(code, message); },
    // A task starts.
    taskBegin() { api.callback = null; prune(); },
    // Timer `id` fell due; a throw propagates to the Dado side (JS0001).
    fire(id) {
      const t = timers.get(id);
      if (!t) return false;
      if (!t.repeat) timers.delete(id);
      within(t.fn, () => t.fn.apply(globalThis, t.args));
      return true;
    },
    // One rendering opportunity: the frame callbacks queued before it.
    rafBegin() { running = [...rafs.keys()]; return running.length; },
    rafRun(i, now) {
      const id = running[i];
      const fn = rafs.get(id);
      if (!fn) return;
      rafs.delete(id);
      within(fn, () => fn(now));
    },
    rafEnd() { running = []; return rafs.size; },
    // Frame callbacks waiting for the next rendering opportunity.
    rafCount() { return rafs.size; },
  };
  return api;
})
