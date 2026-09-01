import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class TokenStorage {
  TokenStorage._();
  static final TokenStorage instance = TokenStorage._();

  final _storage = const FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
  );

  static const _accessKey = 'oruro_access_token';
  static const _refreshKey = 'oruro_refresh_token';
  static const _timeout = Duration(seconds: 3);

  Future<void> saveTokens({required String accessToken, required String refreshToken}) async {
    try {
      await _storage.write(key: _accessKey, value: accessToken).timeout(_timeout);
      await _storage.write(key: _refreshKey, value: refreshToken).timeout(_timeout);
    } catch (e) {
      debugPrint('TokenStorage.saveTokens falló o hizo timeout: $e');
    }
  }

  Future<void> saveAccessToken(String accessToken) async {
    try {
      await _storage.write(key: _accessKey, value: accessToken).timeout(_timeout);
    } catch (e) {
      debugPrint('TokenStorage.saveAccessToken falló o hizo timeout: $e');
    }
  }

  Future<String?> get accessToken async {
    try {
      return await _storage.read(key: _accessKey).timeout(_timeout);
    } catch (e) {
      debugPrint('TokenStorage.accessToken falló o hizo timeout: $e');
      return null;
    }
  }

  Future<String?> get refreshToken async {
    try {
      return await _storage.read(key: _refreshKey).timeout(_timeout);
    } catch (e) {
      debugPrint('TokenStorage.refreshToken falló o hizo timeout: $e');
      return null;
    }
  }

  Future<void> clear() async {
    try {
      await _storage.delete(key: _accessKey).timeout(_timeout);
      await _storage.delete(key: _refreshKey).timeout(_timeout);
    } catch (e) {
      debugPrint('TokenStorage.clear falló o hizo timeout: $e');
    }
  }

  Future<bool> get hasSession async => (await accessToken) != null;
}
