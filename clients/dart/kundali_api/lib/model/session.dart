//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Session {
  /// Returns a new [Session] instance.
  Session({
    required this.accessToken,
    required this.refreshToken,
    this.tokenType,
    required this.expiresIn,
    required this.userId,
    required this.role,
  });

  String accessToken;

  String refreshToken;

  SessionTokenTypeEnum? tokenType;

  /// Access token lifetime in seconds
  int expiresIn;

  String userId;

  SessionRoleEnum role;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Session &&
    other.accessToken == accessToken &&
    other.refreshToken == refreshToken &&
    other.tokenType == tokenType &&
    other.expiresIn == expiresIn &&
    other.userId == userId &&
    other.role == role;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (accessToken.hashCode) +
    (refreshToken.hashCode) +
    (tokenType == null ? 0 : tokenType!.hashCode) +
    (expiresIn.hashCode) +
    (userId.hashCode) +
    (role.hashCode);

  @override
  String toString() => 'Session[accessToken=$accessToken, refreshToken=$refreshToken, tokenType=$tokenType, expiresIn=$expiresIn, userId=$userId, role=$role]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'access_token'] = this.accessToken;
      json[r'refresh_token'] = this.refreshToken;
    if (this.tokenType != null) {
      json[r'token_type'] = this.tokenType;
    } else {
      json[r'token_type'] = null;
    }
      json[r'expires_in'] = this.expiresIn;
      json[r'user_id'] = this.userId;
      json[r'role'] = this.role;
    return json;
  }

  /// Returns a new [Session] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Session? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Session[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Session[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Session(
        accessToken: mapValueOfType<String>(json, r'access_token')!,
        refreshToken: mapValueOfType<String>(json, r'refresh_token')!,
        tokenType: SessionTokenTypeEnum.fromJson(json[r'token_type']),
        expiresIn: mapValueOfType<int>(json, r'expires_in')!,
        userId: mapValueOfType<String>(json, r'user_id')!,
        role: SessionRoleEnum.fromJson(json[r'role'])!,
      );
    }
    return null;
  }

  static List<Session> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Session>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Session.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Session> mapFromJson(dynamic json) {
    final map = <String, Session>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Session.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Session-objects as value to a dart map
  static Map<String, List<Session>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Session>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Session.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'access_token',
    'refresh_token',
    'expires_in',
    'user_id',
    'role',
  };
}


class SessionTokenTypeEnum {
  /// Instantiate a new enum with the provided [value].
  const SessionTokenTypeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const bearer = SessionTokenTypeEnum._(r'bearer');

  /// List of all possible values in this [enum][SessionTokenTypeEnum].
  static const values = <SessionTokenTypeEnum>[
    bearer,
  ];

  static SessionTokenTypeEnum? fromJson(dynamic value) => SessionTokenTypeEnumTypeTransformer().decode(value);

  static List<SessionTokenTypeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SessionTokenTypeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SessionTokenTypeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [SessionTokenTypeEnum] to String,
/// and [decode] dynamic data back to [SessionTokenTypeEnum].
class SessionTokenTypeEnumTypeTransformer {
  factory SessionTokenTypeEnumTypeTransformer() => _instance ??= const SessionTokenTypeEnumTypeTransformer._();

  const SessionTokenTypeEnumTypeTransformer._();

  String encode(SessionTokenTypeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a SessionTokenTypeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  SessionTokenTypeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'bearer': return SessionTokenTypeEnum.bearer;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [SessionTokenTypeEnumTypeTransformer] instance.
  static SessionTokenTypeEnumTypeTransformer? _instance;
}



class SessionRoleEnum {
  /// Instantiate a new enum with the provided [value].
  const SessionRoleEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const user = SessionRoleEnum._(r'user');
  static const tester = SessionRoleEnum._(r'tester');
  static const admin = SessionRoleEnum._(r'admin');

  /// List of all possible values in this [enum][SessionRoleEnum].
  static const values = <SessionRoleEnum>[
    user,
    tester,
    admin,
  ];

  static SessionRoleEnum? fromJson(dynamic value) => SessionRoleEnumTypeTransformer().decode(value);

  static List<SessionRoleEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SessionRoleEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SessionRoleEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [SessionRoleEnum] to String,
/// and [decode] dynamic data back to [SessionRoleEnum].
class SessionRoleEnumTypeTransformer {
  factory SessionRoleEnumTypeTransformer() => _instance ??= const SessionRoleEnumTypeTransformer._();

  const SessionRoleEnumTypeTransformer._();

  String encode(SessionRoleEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a SessionRoleEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  SessionRoleEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'user': return SessionRoleEnum.user;
        case r'tester': return SessionRoleEnum.tester;
        case r'admin': return SessionRoleEnum.admin;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [SessionRoleEnumTypeTransformer] instance.
  static SessionRoleEnumTypeTransformer? _instance;
}


