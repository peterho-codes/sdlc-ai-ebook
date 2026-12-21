// Classify blockquotes into colour-coded callout cards inside mdBook HTML pages.
(function () {
  function tagCallouts() {
    var quotes = document.querySelectorAll("main blockquote");
    for (var i = 0; i < quotes.length; i++) {
      var bq = quotes[i];
      var text = (bq.textContent || "").trim().toLowerCase();
      if (text.indexOf("agent bridge") === 0) {
        bq.classList.add("callout-bridge");
      } else if (text.indexOf("try this") === 0) {
        bq.classList.add("callout-try");
      } else if (text.indexOf("snapshot") === 0) {
        bq.classList.add("callout-snapshot");
      }
    }
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", tagCallouts);
  } else {
    tagCallouts();
  }
})();
