"""Accept only bounded, non-aliased YAML trees for provenance processing."""

import yaml


def structured(text):
    depth = count = 0
    for item in yaml.parse(text, Loader=yaml.SafeLoader):
        count += 1
        if count > 4096 or isinstance(item, yaml.events.AliasEvent):
            raise ValueError("Protected result exceeds structure limits")
        if isinstance(
            item, (yaml.events.MappingStartEvent, yaml.events.SequenceStartEvent)
        ):
            depth += 1
            if depth > 24:
                raise ValueError("Protected result exceeds nesting limit")
        elif isinstance(
            item, (yaml.events.MappingEndEvent, yaml.events.SequenceEndEvent)
        ):
            depth -= 1
    return yaml.safe_load(text)
