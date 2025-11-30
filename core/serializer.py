import os
import json
import base64
from .permissions import CrossPlatformPermissions


class PermissionSerializer:
    def __init__(self):
        self.permissions_manager = CrossPlatformPermissions()

    def serialize(self, input_path, output_path):
        """Сериализовать файл или каталог"""
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input path does not exist: {input_path}")

        if os.path.isfile(input_path):
            self._serialize_file(input_path, output_path)
        elif os.path.isdir(input_path):
            self._serialize_directory(input_path, output_path)
        else:
            raise ValueError("Input path must be a file or directory")

    def _serialize_file(self, file_path, output_path):
        """Сериализовать отдельный файл"""
        # Прочитать содержимое файла
        with open(file_path, 'rb') as f:
            file_data = f.read()

        # Получить права доступа
        permissions = self.permissions_manager.get_permissions(file_path)

        # Создать структуру данных
        serialized_data = {
            'metadata': {
                'version': '1.0',
                'created': self.permissions_manager.current_os,
                'type': 'file',
                'original_name': os.path.basename(file_path)
            },
            'permissions': permissions,
            'content': {
                'data': base64.b64encode(file_data).decode('utf-8')
            }
        }

        # Сохранить в JSON
        with open(output_path, 'w') as f:
            json.dump(serialized_data, f, indent=2)

    def _serialize_directory(self, dir_path, output_path):
        """Сериализовать каталог рекурсивно"""
        serialized_data = {
            'metadata': {
                'version': '1.0',
                'created': self.permissions_manager.current_os,
                'type': 'directory',
                'original_name': os.path.basename(dir_path)
            },
            'permissions': self.permissions_manager.get_permissions(dir_path),
            'content': {
                'children': self._process_directory(dir_path, dir_path)
            }
        }

        # Сохранить в JSON
        with open(output_path, 'w') as f:
            json.dump(serialized_data, f, indent=2)

    def _process_directory(self, root_path, current_path):
        """Рекурсивно обработать содержимое каталога"""
        children = []

        for item in os.listdir(current_path):
            item_path = os.path.join(current_path, item)
            relative_path = os.path.relpath(item_path, root_path)

            if os.path.isfile(item_path):
                # Обработать файл
                with open(item_path, 'rb') as f:
                    file_data = f.read()

                children.append({
                    'type': 'file',
                    'name': item,
                    'relative_path': relative_path,
                    'permissions': self.permissions_manager.get_permissions(item_path),
                    'data': base64.b64encode(file_data).decode('utf-8')
                })

            elif os.path.isdir(item_path):
                # Рекурсивно обработать подкаталог
                children.append({
                    'type': 'directory',
                    'name': item,
                    'relative_path': relative_path,
                    'permissions': self.permissions_manager.get_permissions(item_path),
                    'children': self._process_directory(root_path, item_path)
                })

        return children