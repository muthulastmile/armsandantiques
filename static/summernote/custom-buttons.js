$(document).ready(function () {
  var $summernote = $('#summernote');

  var p = function () {
    var ui = $.summernote.ui;
    var button = ui.button({
      contents: '<b>P</b>',
      tooltip: 'Paragraph',
      click: function () {
        $summernote.summernote('editor.formatPara');
      }
    });
    return button.render();
  };

  var h2 = function () {
    var ui = $.summernote.ui;
    var button = ui.button({
      contents: '<b>H2</b>',
      click: function () {
        $summernote.summernote('editor.formatH2');
      }
    });
    return button.render();
  };
  
  $.extend($.summernote.options, {
    buttons: {
      p: p,
      h2: h2,
    },
  });
});
