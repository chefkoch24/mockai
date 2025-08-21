import copy
import json
import os
from ._default import get_default


class MockAI:

    def __init__(self):
        self.config = {}
        self.commands = {}

    def set_config(self, json_file_path: str):
        # Check if the file exists
        config_path = os.path.join(os.getcwd(), json_file_path)
        if not os.path.isfile(config_path):
            raise FileNotFoundError(f"The specified JSON file was not found: {json_file_path}")

        # Read the json file and set the configuration
        with open(config_path, 'r') as json_file:
            try:
                config_data = json.load(json_file)
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON file: {e}")
        # save the config for later
        self.config = config_data
        self.commands = self._get_commands()

    def _get_commands(self):
        commands = {}
        for k, v in self.config.items():
            if k != '_default':
                path = os.path.join(os.getcwd(), v)
                with open(path, 'r') as json_file:
                    try:
                        value = json.load(json_file)
                        commands[k] = value
                    except json.JSONDecodeError as e:
                        raise ValueError(f"Invalid JSON file: {e}")
        return commands

    def stream_response(self, result):
        text = result['choices'][0]['message']['content']
        texts = text.split(' ')
        for t in texts:
            # Make a copy of the result dictionary to avoid mutating the original
            new_result = copy.deepcopy(result)
            new_result['choices'][0]['message']['content'] = t
            yield new_result

    def get_completion(self, message: str, stream: bool):
        result = self.commands.get(message.strip())
        if result is None:
            # read default data structure to return
            result = self._get_default()
        if stream:
            # If stream is True, return a generator that yields tokens
            return self.stream_response(result)
        else:
            # If stream is False, return the result as it is
            return result

    def _get_default(self):
        default = self.config.get('_default')
        if default is not None:
            path = os.path.join(os.getcwd(), default)
            with open(path, 'r') as json_file:
                default_dict = json.load(json_file)
        else:
            default_dict = get_default()
        return default_dict
