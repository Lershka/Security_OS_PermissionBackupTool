import os
import platform
import stat
import json
from datetime import datetime


class CrossPlatformPermissions:
    def __init__(self):
        self.current_os = platform.system().lower()

    def get_permissions(self, path):
        """Получить права доступа для всех ОС"""
        permissions = {
            'windows': self._get_windows_permissions(path),
            'linux': self._get_linux_permissions(path),
            'macos': self._get_macos_permissions(path),
            'original_os': self.current_os,
            'timestamp': datetime.now().isoformat()
        }
        return permissions

    def _get_windows_permissions(self, path):
        """Получить права доступа в формате Windows"""
        if self.current_os == 'windows':
            try:
                import win32security
                import ntsecuritycon as con

                sd = win32security.GetFileSecurity(path, win32security.DACL_SECURITY_INFORMATION)
                dacl = sd.GetSecurityDescriptorDacl()

                permissions = []
                for i in range(dacl.GetAceCount()):
                    ace = dacl.GetAce(i)
                    permissions.append({
                        'user': win32security.LookupAccountSid(None, ace[2])[0],
                        'access_mask': ace[1],
                        'ace_type': ace[0]
                    })

                return {
                    'owner': win32security.LookupAccountSid(None, sd.GetSecurityDescriptorOwner())[0],
                    'dacl': permissions
                }
            except ImportError:
                pass

        # Fallback для не-Windows систем
        st = os.stat(path)
        return {
            'readonly': not (st.st_mode & stat.S_IWRITE),
            'attributes': st.st_mode
        }

    def _get_linux_permissions(self, path):
        """Получить права доступа в формате Linux"""
        st = os.stat(path)
        return {
            'mode': st.st_mode,
            'uid': st.st_uid,
            'gid': st.st_gid,
            'permissions_octal': oct(st.st_mode)[-3:],
            'permissions_rwx': stat.filemode(st.st_mode)
        }

    def _get_macos_permissions(self, path):
        """Получить права доступа в формате macOS"""
        st = os.stat(path)
        return {
            'mode': st.st_mode,
            'uid': st.st_uid,
            'gid': st.st_gid,
            'flags': getattr(st, 'st_flags', 0) if hasattr(st, 'st_flags') else 0
        }

    def set_permissions(self, path, permissions):
        """Установить права доступа"""
        target_os = platform.system().lower()

        # Попробовать установить права для текущей ОС
        if target_os in permissions:
            os_perms = permissions[target_os]
            try:
                if target_os == 'linux' or target_os == 'macos':
                    if 'mode' in os_perms:
                        os.chmod(path, os_perms['mode'])
                    if 'uid' in os_perms and 'gid' in os_perms:
                        os.chown(path, os_perms['uid'], os_perms['gid'])

                elif target_os == 'windows':
                    if 'readonly' in os_perms:
                        if os_perms['readonly']:
                            os.chmod(path, stat.S_IREAD)
                        else:
                            os.chmod(path, stat.S_IREAD | stat.S_IWRITE)
            except (OSError, PermissionError) as e:
                print(f"Warning: Could not set all permissions for {path}: {e}")

        # Сохранить все права в метаданные файла
        self._save_permissions_metadata(path, permissions)

    def _save_permissions_metadata(self, path, permissions):
        """Сохранить права доступа в скрытый файл метаданных"""
        meta_path = path + '.permissions_meta'
        try:
            with open(meta_path, 'w') as f:
                json.dump(permissions, f, indent=2)
        except IOError:
            pass