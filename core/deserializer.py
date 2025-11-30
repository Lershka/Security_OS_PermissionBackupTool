import os
import json
import base64
from .permissions import CrossPlatformPermissions


class PermissionDeserializer:
    def __init__(self):
        self.permissions_manager = CrossPlatformPermissions()

    def deserialize(self, input_path, output_path):
        """Десериализовать файл или каталог"""
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file does not exist: {input_path}")

        # Прочитать сериализованные данные
        with open(input_path, 'r') as f:
            serialized_data = json.load(f)

        # Восстановить файл или каталог
        if serialized_data['metadata']['type'] == 'file':
            self._deserialize_file(serialized_data, output_path)
        elif serialized_data['metadata']['type'] == 'directory':
            self._deserialize_directory(serialized_data, output_path)
        else:
            raise ValueError("Unknown serialized type")

    def _deserialize_file(self, data, output_path):
        """Десериализовать файл"""
        # Декодировать данные
        file_data = base64.b64decode(data['content']['data'])

        # Создать файл
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)

        with open(output_path, 'wb') as f:
            f.write(file_data)

        # Установить права доступа
        self.permissions_manager.set_permissions(output_path, data['permissions'])

    def _deserialize_directory(self, data, output_path):
        """Десериализовать каталог"""
        # Создать корневой каталог
        os.makedirs(output_path, exist_ok=True)

        # Установить права для корневого каталога
        self.permissions_manager.set_permissions(output_path, data['permissions'])

        # Восстановить содержимое рекурсивно
        self._restore_children(data['content']['children'], output_path)

    def _restore_children(self, children, parent_path):
        """Восстановить дочерние элементы"""
        for child in children:
            child_path = os.path.join(parent_path, child['name'])

            if child['type'] == 'file':
                # Восстановить файл
                file_data = base64.b64decode(child['data'])
                with open(child_path, 'wb') as f:
                    f.write(file_data)

                # Установить права доступа
                self.permissions_manager.set_permissions(child_path, child['permissions'])

            elif child['type'] == 'directory':
                # Создать подкаталог
                os.makedirs(child_path, exist_ok=True)

                # Установить права доступа
                self.permissions_manager.set_permissions(child_path, child['permissions'])

                # Рекурсивно восстановить содержимое
                if 'children' in child:
                    self._restore_children(child['children'], child_path)