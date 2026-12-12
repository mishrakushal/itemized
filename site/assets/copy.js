// Copy buttons for the install commands. The page works without this file:
// the buttons stay hidden and the commands stay selectable.
(function () {
  var status = document.getElementById("copy-status");
  document.querySelectorAll("button.copy[data-copy]").forEach(function (button) {
    var code = document.getElementById(button.getAttribute("data-copy"));
    var label = button.firstElementChild;
    if (!code || !label) return;
    button.hidden = false;
    button.addEventListener("click", function () {
      var lines = Array.prototype.map.call(code.querySelectorAll(".ln"), function (line) {
        return line.textContent;
      });
      var reset = function () {
        button.removeAttribute("data-done");
        label.textContent = "Copy";
      };
      var copied = function () {
        button.setAttribute("data-done", "");
        label.textContent = "Copied";
        status.textContent = "Copied to the clipboard.";
        setTimeout(reset, 2000);
      };
      var select = function () {
        var range = document.createRange();
        range.selectNodeContents(code);
        var selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        status.textContent = "The command is selected. Copy it with your keyboard.";
      };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(lines.join("\n")).then(copied, select);
      } else {
        select();
      }
    });
  });
})();
