import json
import types
import typing
from litellm import CustomStreamWrapper

import pytest

from mockai.main import mock_completion, set_config

set_config('config.json')

with open('mock_responses/default.json', 'r') as json_file:
    DEFAULT_RESPONSE = json.load(json_file)



def test_mock_completion():
    # Test with last message as a string
    messages = ["/default"]
    completion = mock_completion(messages)
    assert completion == DEFAULT_RESPONSE

    # Test with last message as a dictionary with 'text' key
    messages = [{"text": "/default"}]
    completion = mock_completion(messages)
    assert completion == DEFAULT_RESPONSE

    # Test with last message as a dictionary with 'content' key
    messages = [{"content": "/default"}]
    completion = mock_completion(messages)
    assert completion == DEFAULT_RESPONSE

    # Test with last message as a dictionary without 'text' or 'content' key
    messages = [{"role": "john", "field": "/default"}]
    with pytest.raises(KeyError):
        mock_completion(messages)

    # Test with empty message list
    messages = []
    with pytest.raises(IndexError):
        mock_completion(messages)


# TODO:
def parse_mock_streaming(completion, model):
    return CustomStreamWrapper(completion, model)

def test_stream_mock_completion():
    messages = ["/default"]
    completion = mock_completion(messages, stream=True)
    assert isinstance(completion, types.GeneratorType)

    result = parse_mock_streaming(completion, 'gpt-3.5-turbo')

