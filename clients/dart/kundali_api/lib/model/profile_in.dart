//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ProfileIn {
  /// Returns a new [ProfileIn] instance.
  ProfileIn({
    required this.name,
    this.relation,
    this.gender,
    required this.birth,
    this.birthTimeSource,
    this.settings,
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
  ProfileInBirthTimeSourceEnum? birthTimeSource;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  ChartSettings? settings;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ProfileIn &&
    other.name == name &&
    other.relation == relation &&
    other.gender == gender &&
    other.birth == birth &&
    other.birthTimeSource == birthTimeSource &&
    other.settings == settings;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (name.hashCode) +
    (relation == null ? 0 : relation!.hashCode) +
    (gender == null ? 0 : gender!.hashCode) +
    (birth.hashCode) +
    (birthTimeSource == null ? 0 : birthTimeSource!.hashCode) +
    (settings == null ? 0 : settings!.hashCode);

  @override
  String toString() => 'ProfileIn[name=$name, relation=$relation, gender=$gender, birth=$birth, birthTimeSource=$birthTimeSource, settings=$settings]';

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
    return json;
  }

  /// Returns a new [ProfileIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ProfileIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ProfileIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ProfileIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ProfileIn(
        name: mapValueOfType<String>(json, r'name')!,
        relation: Relation.fromJson(json[r'relation']),
        gender: Gender.fromJson(json[r'gender']),
        birth: BirthDetails.fromJson(json[r'birth'])!,
        birthTimeSource: ProfileInBirthTimeSourceEnum.fromJson(json[r'birth_time_source']),
        settings: ChartSettings.fromJson(json[r'settings']),
      );
    }
    return null;
  }

  static List<ProfileIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ProfileIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ProfileIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ProfileIn> mapFromJson(dynamic json) {
    final map = <String, ProfileIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ProfileIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ProfileIn-objects as value to a dart map
  static Map<String, List<ProfileIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ProfileIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ProfileIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'name',
    'birth',
  };
}

/// Where the birth time comes from. Documented times (certificate, hospital record) are the only ones used for learning and backtests.
class ProfileInBirthTimeSourceEnum {
  /// Instantiate a new enum with the provided [value].
  const ProfileInBirthTimeSourceEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const birthCertificate = ProfileInBirthTimeSourceEnum._(r'birth_certificate');
  static const hospitalRecord = ProfileInBirthTimeSourceEnum._(r'hospital_record');
  static const familyMemory = ProfileInBirthTimeSourceEnum._(r'family_memory');
  static const estimate = ProfileInBirthTimeSourceEnum._(r'estimate');

  /// List of all possible values in this [enum][ProfileInBirthTimeSourceEnum].
  static const values = <ProfileInBirthTimeSourceEnum>[
    birthCertificate,
    hospitalRecord,
    familyMemory,
    estimate,
  ];

  static ProfileInBirthTimeSourceEnum? fromJson(dynamic value) => ProfileInBirthTimeSourceEnumTypeTransformer().decode(value);

  static List<ProfileInBirthTimeSourceEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ProfileInBirthTimeSourceEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ProfileInBirthTimeSourceEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ProfileInBirthTimeSourceEnum] to String,
/// and [decode] dynamic data back to [ProfileInBirthTimeSourceEnum].
class ProfileInBirthTimeSourceEnumTypeTransformer {
  factory ProfileInBirthTimeSourceEnumTypeTransformer() => _instance ??= const ProfileInBirthTimeSourceEnumTypeTransformer._();

  const ProfileInBirthTimeSourceEnumTypeTransformer._();

  String encode(ProfileInBirthTimeSourceEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ProfileInBirthTimeSourceEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ProfileInBirthTimeSourceEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'birth_certificate': return ProfileInBirthTimeSourceEnum.birthCertificate;
        case r'hospital_record': return ProfileInBirthTimeSourceEnum.hospitalRecord;
        case r'family_memory': return ProfileInBirthTimeSourceEnum.familyMemory;
        case r'estimate': return ProfileInBirthTimeSourceEnum.estimate;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ProfileInBirthTimeSourceEnumTypeTransformer] instance.
  static ProfileInBirthTimeSourceEnumTypeTransformer? _instance;
}


