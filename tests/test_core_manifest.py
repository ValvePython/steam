import unittest
from base64 import b64encode

from steam.core.crypto import symmetric_encrypt
from steam.core.manifest import DepotManifest


class DepotManifestTestCase(unittest.TestCase):
    def test_decrypted_paths_serialize_without_null_terminators(self):
        key = b'1' * 32
        manifest = DepotManifest()
        manifest.metadata.filenames_encrypted = True
        mapping = manifest.payload.mappings.add()
        mapping.filename = b64encode(symmetric_encrypt(b'folder\\link\x00', key))
        mapping.linktarget = b64encode(symmetric_encrypt(b'file with trailing space \x00', key))
        mapping = manifest.payload.mappings.add()
        mapping.filename = b64encode(symmetric_encrypt(b'file without terminator', key))

        manifest.decrypt_filenames(key)
        restored = DepotManifest(manifest.serialize())

        self.assertFalse(restored.filenames_encrypted)
        self.assertEqual(
            [(mapping.filename, mapping.linktarget) for mapping in restored.payload.mappings],
            [('folder\\link', 'file with trailing space '), ('file without terminator', '')],
        )
