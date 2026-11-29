/* Typed chat blocks. All provider data enters the DOM as text. */
const chatComponents = (() => {
  const locale = "de-DE";
  const dateTime = new Intl.DateTimeFormat(locale, {dateStyle:"medium",timeStyle:"short"});
  const dateOnly = new Intl.DateTimeFormat(locale, {dateStyle:"medium"});
  const number = new Intl.NumberFormat(locale, {maximumFractionDigits:8});
  const sign = new Intl.NumberFormat(locale, {maximumFractionDigits:2, signDisplay:"exceptZero"});
  const prices = new Map();
  const history = new Map();
  const pendingPlots = new WeakMap();
  const visiblePlots = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.target.isConnected || entry.isIntersecting) {
        visiblePlots.unobserve(entry.target);
        if (entry.isIntersecting) pendingPlots.get(entry.target)?.();
        pendingPlots.delete(entry.target);
      }
    }
  }, {rootMargin:"180px"});
  let loading = Promise.resolve();
  const units = {"troy-ounce":"je Feinunze","units-per-eur":"je Euro",unit:"je Einheit",share:"je Aktie"};
  const qualities = {"daily-close":"Tagesschluss","spot":"Spotkurs","reference-fx":"Referenzkurs"};
  const periods = [["1w","1 Woche"],["1m","1 Monat"],["3m","3 Monate"],["1y","1 Jahr"],["max","Maximum"]];

  function node(tag, text, className) {
    const item = document.createElement(tag);
    if (className) item.className = className;
    if (text !== undefined) item.textContent = text;
    return item;
  }

  function stamp(raw, short = false) {
    if (!raw) return "";
    if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) {
      const [year,month,day] = raw.split("-").map(Number);
      return dateOnly.format(new Date(year,month-1,day));
    }
    const time = new Date(raw);
    return Number.isNaN(time.getTime()) ? "" : (short ? dateOnly : dateTime).format(time);
  }

  function price(value, currency) {
    if (!prices.has(currency)) {
      try {
        prices.set(currency, new Intl.NumberFormat(locale, {style:"currency",currency,maximumFractionDigits:8}));
      } catch {
        return number.format(value) + " " + currency;
      }
    }
    return prices.get(currency).format(value);
  }

  function urlLink(raw, label) {
    try {
      const url = new URL(raw);
      if (!["https:","http:"].includes(url.protocol) || url.username || url.password) return null;
      const link = node("a",label,"rich-link");
      link.href = url.href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      return link;
    } catch { return null; }
  }

  function svg(tag, attributes, text) {
    const item = document.createElementNS("http://www.w3.org/2000/svg",tag);
    for (const [key,value] of Object.entries(attributes)) item.setAttribute(key,value);
    if (text !== undefined) item.textContent = text;
    return item;
  }

  function chart(data, format = value => number.format(value) + (data.unit ? " " + data.unit : "")) {
    const points = data.points;
    const bar = data.variant === "bar";
    const box = node("figure",undefined,"rich-chart");
    if (data.title) box.append(node("figcaption",data.title));
    const values = points.map(point => point.value);
    let low = Math.min(...values), high = Math.max(...values);
    if (bar) { low = Math.min(0,low); high = Math.max(0,high); }
    if (low === high) { low -= Math.max(Math.abs(low)*.01,1e-9); high += Math.max(Math.abs(high)*.01,1e-9); }
    const timestamps = points.map(point => Date.parse(point.time));
    const timed = !bar && timestamps.every(Number.isFinite) && timestamps[0] !== timestamps.at(-1);
    const scale = new Intl.NumberFormat(locale, Math.max(Math.abs(low),Math.abs(high)) >= 1e6
      ? {notation:"compact",maximumFractionDigits:2}
      : {maximumFractionDigits:Math.min(7,Math.max(0,Math.ceil(-Math.log10((high-low)/3))))});
    const plot = svg("svg",{viewBox:"0 0 590 186",role:"img","aria-label":data.title || "Kursverlauf"});
    const x = i => 101 + (bar ? (i+.5)/points.length : timed ? (timestamps[i]-timestamps[0])/(timestamps.at(-1)-timestamps[0])
      : points.length===1 ? .5 : i/(points.length-1))*466;
    const y = value => 164-(value-low)/(high-low)*146;
    for (let i=0;i<=3;i++) {
      const tick = low+(high-low)*i/3;
      plot.append(svg("line",{x1:100,x2:569,y1:y(tick),y2:y(tick),class:"chart-guide"}));
      plot.append(svg("text",{x:94,y:y(tick)+4,"text-anchor":"end",class:"chart-text"},scale.format(tick)));
    }
    if (bar) {
      const width = Math.min(39,466/points.length*.66);
      points.forEach((point,i) => plot.append(svg("rect",{x:x(i)-width/2,y:Math.min(y(0),y(point.value)),
        width,height:Math.max(1,Math.abs(y(0)-y(point.value))),rx:2,class:"chart-bar"})));
    } else {
      plot.append(svg("polyline",{points:points.map((point,i) => [x(i),y(point.value)].join(",")).join(" "),
        class:"chart-line","vector-effect":"non-scaling-stroke"}));
    }
    const marker = svg("circle",{r:4,class:"chart-marker"});
    plot.append(marker);
    const caption = node("output",undefined,"chart-value");
    const slider = node("input",undefined,"chart-slider");
    slider.type = "range";
    slider.min = 0;
    slider.max = points.length-1;
    slider.setAttribute("aria-label","Datenpunkt auswählen");
    function select(index) {
      const point = points[index];
      marker.setAttribute("cx",x(index));
      marker.setAttribute("cy",y(point.value));
      const label = point.label || stamp(point.time);
      caption.textContent = [label,format(point.value)].filter(Boolean).join(" · ");
      slider.value = index;
      slider.setAttribute("aria-valuetext",caption.textContent);
    }
    function locate(event) {
      const bound = plot.getBoundingClientRect();
      const position = (event.clientX-bound.left)*590/bound.width;
      let nearest = 0;
      for (let i=1;i<points.length;i++) if (Math.abs(x(i)-position)<Math.abs(x(nearest)-position)) nearest=i;
      select(nearest);
    }
    plot.addEventListener("pointermove",event => { if (event.pointerType==="mouse") locate(event); });
    plot.addEventListener("click",locate);
    slider.addEventListener("input",() => select(Number(slider.value)));
    select(points.length-1);
    const endpoints = node("div",undefined,"chart-endpoints");
    endpoints.append(node("span",points[0].label || stamp(points[0].time,true)),
                     node("span",points.at(-1).label || stamp(points.at(-1).time,true)));
    box.append(plot,endpoints,caption);
    if (points.length > 1) box.append(slider);
    return box;
  }

  function change(data, currency) {
    if (!data) return "Kein vergleichbarer früherer Kurs";
    const absolute = (data.absolute > 0 ? "+" : "") + price(data.absolute,currency);
    return absolute + " (" + sign.format(data.percent) + " %) · seit " + stamp(data.since);
  }

  function loadHistory(path) {
    if (!history.has(path)) {
      const result = loading.then(() => api(path));
      loading = result.catch(() => {});
      history.set(path,result);
      if (history.size > 48) history.delete(history.keys().next().value);
      result.catch(() => history.delete(path));
    }
    return history.get(path);
  }

  function market(data, args) {
    const quote = data.quote;
    const body = node("section",undefined,"rich-panel market-card");
    const header = node("div",undefined,"rich-heading");
    const badge = node("span",data.stale ? "Veralteter Kurs" : (qualities[quote.quality] || quote.quality),
                       data.stale ? "rich-tag warning" : "rich-tag");
    header.append(node("h3",data.title+" · "+quote.symbol),badge);
    const metadata = [stamp(data.observed_at),quote.source,quote.currency,qualities[quote.quality] || quote.quality].filter(Boolean);
    body.append(header,node("strong",price(data.price,quote.currency),"rich-number"),
                node("p",units[quote.unit] || quote.unit,"rich-muted"),
                node("p",change(data.change,quote.currency),data.change ? "rich-change" : "rich-muted"),
                node("p",metadata.join(" · "),"rich-muted"));
    if (data.attribution) body.append(node("small",data.attribution,"rich-muted"));
    if (!data.history) {
      body.append(node("p","Zu wenige vergleichbare Kursdaten für ein Diagramm.","rich-muted"));
      return body;
    }

    const series = data.history;
    const timeline = node("div",undefined,"market-history");
    const heading = [series.source,qualities[series.quality] || series.quality,series.currency].join(" · ");
    const controls = node("div",undefined,"rich-periods");
    controls.setAttribute("role","group");
    controls.setAttribute("aria-label","Zeitraum für "+quote.symbol);
    const region = node("div",undefined,"market-plot");
    let sequence = 0;
    const choices = periods.map(([key,label]) => {
      const item = node("button",label);
      item.type = "button";
      item.setAttribute("aria-pressed","false");
      item.addEventListener("click",() => {
        visiblePlots.unobserve(timeline);
        pendingPlots.delete(timeline);
        void draw(key,item);
      });
      return item;
    });
    async function draw(period,active) {
      const turn = ++sequence;
      for (const button of choices) button.setAttribute("aria-pressed",String(button===active));
      region.replaceChildren(node("p","Kursverlauf wird geladen …","rich-muted"));
      const params = new URLSearchParams({component:args.index,period});
      const path = `intelligence/chats/${args.chat}/messages/${args.message}/market-history?${params}`;
      try {
        const data = await loadHistory(path);
        if (turn !== sequence) return;
        const parts = [];
        if (data.points.length >= 2) {
          parts.push(chart({variant:"line",title:"Kursverlauf "+quote.symbol,points:data.points},
                          value => price(value,series.currency)));
          if (data.change) parts.push(node("p",change(data.change,series.currency),"rich-muted"));
        } else parts.push(node("p","In diesem Zeitraum fehlen vergleichbare Datenpunkte. Wähle einen längeren Zeitraum.","rich-muted"));
        if (data.partial && data.points.length >= 2) parts.push(node("p","Der Zeitraum ist nur teilweise abgedeckt.","rich-muted"));
        if (data.sampled) parts.push(node("p","Auswahl vorhandener Messpunkte für die Anzeige.","rich-muted"));
        region.replaceChildren(...parts);
      } catch (error) {
        if (turn === sequence) region.replaceChildren(node("p",error.message,"rich-muted"));
      }
    }
    if (args.internal) {
      body.append(node("p","Der Kursverlauf ist im Modus Alle verfügbar.","rich-muted"));
      return body;
    }
    timeline.append(node("p",heading,"rich-muted"), controls, region);
    controls.append(...choices);
    body.append(timeline);
    const initial = periods.findIndex(([id]) => id === data.period);
    const defaultIndex = initial >= 0 ? initial : 1;
    pendingPlots.set(timeline,() => void draw(periods[defaultIndex][0],choices[defaultIndex]));
    visiblePlots.observe(timeline);
    return body;
  }

  function table(data) {
    const wrapper = node("div",undefined,"rich-table");
    wrapper.tabIndex = 0;
    wrapper.setAttribute("aria-label",data.title);
    const grid = node("table");
    grid.append(node("caption",data.title));
    const head = node("thead"), header = node("tr"), body = node("tbody");
    for (const col of data.columns) {
      const cell = node("th",col);
      cell.scope = "col";
      header.append(cell);
    }
    head.append(header);
    for (const row of data.rows) {
      const tr = node("tr");
      for (const field of row) tr.append(node("td",typeof field==="number" ? number.format(field) :
        /^\d{4}-\d{2}-\d{2}T/.test(field ?? "") ? stamp(field) : field ?? "—"));
      body.append(tr);
    }
    grid.append(head,body);
    wrapper.append(grid);
    return wrapper;
  }

  function render(block, args) {
    if (block.type === "markdown") return args.markdown(block.text);
    if (block.type === "market") return market(block,args);
    if (block.type === "table") return table(block);
    if (block.type === "chart") return chart(block);
    if (block.type === "notice") return node("p",block.text,"rich-notice "+block.level);
    const section = node("section",undefined,"rich-panel rich-"+block.type);
    section.append(node("h3",block.title));
    if (block.type === "status" || block.type === "metric") {
      const value = block.value == null ? block.state : number.format(block.value) + (block.unit ? " "+block.unit : "");
      section.append(node("strong",value,"rich-number "+(block.tone || "")));
      if (block.type === "status") {
        const details = node("details");
        details.append(node("summary","Entitätsdetails"),node("p",block.entity),node("p",stamp(block.observed_at)));
        section.append(details);
      }
    } else if (block.type === "news") {
      section.append(node("p",[block.source,block.published_at ? stamp(block.published_at) :
        "Erfasst "+stamp(block.observed_at)].filter(Boolean).join(" · "),"rich-muted"));
      if (block.summary) section.append(node("p",block.summary));
      if (block.url) {
        const link = urlLink(block.url,"Originalquelle");
        if (link) section.append(link);
      }
    } else if (block.type === "agenda") {
      const list = node("ul");
      for (const item of block.items) {
        const row = node("li");
        row.append(node("span",item.title),node("small",[stamp(item.date),item.status].filter(Boolean).join(" · "),"rich-muted"));
        list.append(row);
      }
      section.append(list);
    }
    return section;
  }

  return {render,urlLink,stamp,clear:() => history.clear()};
})();
