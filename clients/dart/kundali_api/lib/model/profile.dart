//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Profile {
  /// Returns a new [Profile] instance.
  Profile({
    required this.name,
    this.relation,
    this.gender,
    required this.birth,
    this.birthTimeSource,
    this.settings,
    required this.id,
    required this.createdAt,
    required this.updatedAt,
  });

  String name;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  Relation? relation;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  Gender? gender;

  BirthDetails birth;

  /// Where the birth time comes from. Documented times (certificate, hospital record) are the only ones used for learning and backtests.
  ProfileBirthTimeSourceEnum? birthTimeSource;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  ChartSettings? settings;

  String id;

  DateTime createdAt;

  DateTime updatedAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Profile &&
    other.name == name &&
    other.relation == relation &&
    other.gender == gender &&
    other.birth == birth &&
    other.birthTimeSource == birthTimeSource &&
    other.settings == settings &&
    other.id == id &&
    other.createdAt == createdAt &&
    other.updatedAt == updatedAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (name.hashCode) +
    (relation == null ? 0 : relation!.hashCode) +
    (gender == null ? 0 : gender!.hashCode) +
    (birth.hashCode) +
    (birthTimeSource == null ? 0 : birthTimeSource!.hashCode) +
    (settings == null ? 0 : settings!.hashCode) +
    (id.hashCode) +
    (createdAt.hashCode) +
    (updatedAt.hashCode);

  @override
  String toString() => 'Profile[name=$name, relation=$relation, gender=$gender, birth=$birth, birthTimeSource=$birthTimeSource, settings=$settings, id=$id, createdAt=$createdAt, updatedAt=$updatedAt]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'name'] = this.name;
    if (this.relation != null) {
      json[r'relation'] = this.relation;
    } else {
      json[r'relation'] = null;
    }
    if (this.gender != null) {
      json[r'gender'] = this.gender;
    } else {
      json[r'gender'] = null;
    }
      json[r'birth'] = this.birth;
    if (this.birthTimeSource != null) {
      json[r'birth_time_source'] = this.birthTimeSource;
    } else {
      json[r'birth_time_source'] = null;
    }
    if (this.settings != null) {
      json[r'settings'] = this.settings;
    } else {
      json[r'settings'] = null;
    }
      json[r'id'] = this.id;
      json[r'created_at'] = this.createdAt.toUtc().toIso8601String();
      json[r'updated_at'] = this.updatedAt.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [Profile] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Profile? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Profile[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Profile[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Profile(
        name: mapValueOfType<String>(json, r'name')!,
        relation: Relation.fromJson(json[r'relation']),
        gender: Gender.fromJson(json[r'gender']),
        birth: BirthDetails.fromJson(json[r'birth'])!,
        birthTimeSource: ProfileBirthTimeSourceEnum.fromJson(json[r'birth_time_source']),
        settings: ChartSettings.fromJson(json[r'settings']),
        id: mapValueOfType<String>(json, r'id')!,
        createdAt: mapDateTime(json, r'created_at', r'')!,
        updatedAt: mapDateTime(json, r'updated_at', r'')!,
      );
    }
    return null;
  }

  static List<Profile> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Profile>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Profile.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Profile> mapFromJson(dynamic json) {
    final map = <String, Profile>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Profile.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Profile-objects as value to a dart map
  static Map<String, List<Profile>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Profile>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Profile.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'name',
    'birth',
    'id',
    'created_at',
    'updated_at',
  };
}

/// Where the birth time comes from. Documented times (certificate, hospital record) are the only ones used for learning and backtests.
class ProfileBirthTimeSourceEnum {
  /// Instantiate a new enum with the provided [value].
  const ProfileBirthTimeSourceEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const birthCertificate = ProfileBirthTimeSourceEnum._(r'birth_certificate');
  static const hospitalRecord = ProfileBirthTimeSourceEnum._(r'hospital_record');
  static const familyMemory = ProfileBirthTimeSourceEnum._(r'family_memory');
  static const estimate = ProfileBirthTimeSourceEnum._(r'estimate');

  /// List of all possible values in this [enum][ProfileBirthTimeSourceEnum].
  static const values = <ProfileBirthTimeSourceEnum>[
    birthCertificate,
    hospitalRecord,
    familyMemory,
    estimate,
  ];

  static ProfileBirthTimeSourceEnum? fromJson(dynamic value) => ProfileBirthTimeSourceEnumTypeTransformer().decode(value);

  static List<ProfileBirthTimeSourceEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ProfileBirthTimeSourceEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ProfileBirthTimeSourceEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ProfileBirthTimeSourceEnum] to String,
/// and [decode] dynamic data back to [ProfileBirthTimeSourceEnum].
class ProfileBirthTimeSourceEnumTypeTransformer {
  factory ProfileBirthTimeSourceEnumTypeTransformer() => _instance ??= const ProfileBirthTimeSourceEnumTypeTransformer._();

  const ProfileBirthTimeSourceEnumTypeTransformer._();

  String encode(ProfileBirthTimeSourceEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ProfileBirthTimeSourceEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ProfileBirthTimeSourceEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'birth_certificate': return ProfileBirthTimeSourceEnum.birthCertificate;
        case r'hospital_record': return ProfileBirthTimeSourceEnum.hospitalRecord;
        case r'family_memory': return ProfileBirthTimeSourceEnum.familyMemory;
        case r'estimate': return ProfileBirthTimeSourceEnum.estimate;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ProfileBirthTimeSourceEnumTypeTransformer] instance.
  static ProfileBirthTimeSourceEnumTypeTransformer? _instance;
}


