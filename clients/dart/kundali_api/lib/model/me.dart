//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Me {
  /// Returns a new [Me] instance.
  Me({
    required this.userId,
    this.email,
    required this.role,
    required this.language,
    required this.createdAt,
    required this.profiles,
    required this.consent,
    required this.privacyNoticeVersion,
    required this.privacyAcceptedAt,
  });

  String userId;

  /// The account's sign-in email (yours only)
  String? email;

  MeRoleEnum role;

  String language;

  DateTime createdAt;

  int profiles;

  Consent? consent;

  String? privacyNoticeVersion;

  DateTime? privacyAcceptedAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Me &&
    other.userId == userId &&
    other.email == email &&
    other.role == role &&
    other.language == language &&
    other.createdAt == createdAt &&
    other.profiles == profiles &&
    other.consent == consent &&
    other.privacyNoticeVersion == privacyNoticeVersion &&
    other.privacyAcceptedAt == privacyAcceptedAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (userId.hashCode) +
    (email == null ? 0 : email!.hashCode) +
    (role.hashCode) +
    (language.hashCode) +
    (createdAt.hashCode) +
    (profiles.hashCode) +
    (consent == null ? 0 : consent!.hashCode) +
    (privacyNoticeVersion == null ? 0 : privacyNoticeVersion!.hashCode) +
    (privacyAcceptedAt == null ? 0 : privacyAcceptedAt!.hashCode);

  @override
  String toString() => 'Me[userId=$userId, email=$email, role=$role, language=$language, createdAt=$createdAt, profiles=$profiles, consent=$consent, privacyNoticeVersion=$privacyNoticeVersion, privacyAcceptedAt=$privacyAcceptedAt]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'user_id'] = this.userId;
    if (this.email != null) {
      json[r'email'] = this.email;
    } else {
      json[r'email'] = null;
    }
      json[r'role'] = this.role;
      json[r'language'] = this.language;
      json[r'created_at'] = this.createdAt.toUtc().toIso8601String();
      json[r'profiles'] = this.profiles;
    if (this.consent != null) {
      json[r'consent'] = this.consent;
    } else {
      json[r'consent'] = null;
    }
    if (this.privacyNoticeVersion != null) {
      json[r'privacy_notice_version'] = this.privacyNoticeVersion;
    } else {
      json[r'privacy_notice_version'] = null;
    }
    if (this.privacyAcceptedAt != null) {
      json[r'privacy_accepted_at'] = this.privacyAcceptedAt!.toUtc().toIso8601String();
    } else {
      json[r'privacy_accepted_at'] = null;
    }
    return json;
  }

  /// Returns a new [Me] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Me? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Me[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Me[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Me(
        userId: mapValueOfType<String>(json, r'user_id')!,
        email: mapValueOfType<String>(json, r'email'),
        role: MeRoleEnum.fromJson(json[r'role'])!,
        language: mapValueOfType<String>(json, r'language')!,
        createdAt: mapDateTime(json, r'created_at', r'')!,
        profiles: mapValueOfType<int>(json, r'profiles')!,
        consent: Consent.fromJson(json[r'consent']),
        privacyNoticeVersion: mapValueOfType<String>(json, r'privacy_notice_version'),
        privacyAcceptedAt: mapDateTime(json, r'privacy_accepted_at', r''),
      );
    }
    return null;
  }

  static List<Me> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Me>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Me.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Me> mapFromJson(dynamic json) {
    final map = <String, Me>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Me.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Me-objects as value to a dart map
  static Map<String, List<Me>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Me>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Me.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'user_id',
    'role',
    'language',
    'created_at',
    'profiles',
    'consent',
    'privacy_notice_version',
    'privacy_accepted_at',
  };
}


class MeRoleEnum {
  /// Instantiate a new enum with the provided [value].
  const MeRoleEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const user = MeRoleEnum._(r'user');
  static const tester = MeRoleEnum._(r'tester');
  static const admin = MeRoleEnum._(r'admin');

  /// List of all possible values in this [enum][MeRoleEnum].
  static const values = <MeRoleEnum>[
    user,
    tester,
    admin,
  ];

  static MeRoleEnum? fromJson(dynamic value) => MeRoleEnumTypeTransformer().decode(value);

  static List<MeRoleEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MeRoleEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MeRoleEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [MeRoleEnum] to String,
/// and [decode] dynamic data back to [MeRoleEnum].
class MeRoleEnumTypeTransformer {
  factory MeRoleEnumTypeTransformer() => _instance ??= const MeRoleEnumTypeTransformer._();

  const MeRoleEnumTypeTransformer._();

  String encode(MeRoleEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a MeRoleEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  MeRoleEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'user': return MeRoleEnum.user;
        case r'tester': return MeRoleEnum.tester;
        case r'admin': return MeRoleEnum.admin;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [MeRoleEnumTypeTransformer] instance.
  static MeRoleEnumTypeTransformer? _instance;
}


