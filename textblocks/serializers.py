from rest_framework import serializers
import markdown

from .models import BlockType


class BlockSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ('block_type', 'image', 'url', 'text', 'markdown')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        fields = BlockType.fields[instance.block_type]
        new_data = {f: data.get(f) for f in fields}
        new_data['block_type'] = data['block_type']
        if instance.block_type == BlockType.TEXT and instance.markdown:
            new_data['text'] = markdown.markdown(new_data['text'])
        return new_data
