django.jQuery(function ($) {

  function updateBlockType($select) {
    var $option = $select.find('option:selected');
    var allFields = $select.data('all-fields');
    var blockFields = $option.data('fields');
    var $fieldset = $select.closest('fieldset');

    for (var i=0; i<allFields.length; i++) {
      var fieldName = allFields[i];
      var $fieldRow = $fieldset.children('.field-' + fieldName);

      if (blockFields.indexOf(fieldName) === -1) {
        $fieldRow.hide();
      } else {
        $fieldRow.show();
      }
    }
  }

  // initialize block types on existent nodes
  $('select[name$="-block_type"]').each(function () {
    var $select = $(this);
    updateBlockType($select);
  });

  // update block type when value changed
  $(document).on('change','select[name$="-block_type"]', function (e) {
    var $select = $(this);
    updateBlockType($select);
  });

  // update block type when new row added
  $(document).on('formset:added', function(e, $row, formsetName) {
    if (formsetName.indexOf('_blocks') === -1) {
      return
    }
    var $select = $row.find('select[name$="-block_type"]');
    updateBlockType($select);
  });

});
