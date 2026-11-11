//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PanchangSettings {
  /// Returns a new [PanchangSettings] instance.
  PanchangSettings({
    this.ayanamsa,
    this.sunrise,
    this.monthSystem,
    this.abhijitWednesdayException = true,
  });

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  Ayanamsa? ayanamsa;

  /// upper_limb: upper edge + refraction (almanac); disc_center: centre + refraction; hindu: centre, no refraction
  PanchangSettingsSunriseEnum? sunrise;

  /// auto: by region (Purnimanta in North Indian states, else Amanta); amanta/purnimanta: user preference, overrides the region
  PanchangSettingsMonthSystemEnum? monthSystem;

  /// Mark Abhijit muhurat as not auspicious on Wednesdays (Drik)
  bool abhijitWednesdayException;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PanchangSettings &&
    other.ayanamsa == ayanamsa &&
    other.sunrise == sunrise &&
    other.monthSystem == monthSystem &&
    other.abhijitWednesdayException == abhijitWednesdayException;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (ayanamsa == null ? 0 : ayanamsa!.hashCode) +
    (sunrise == null ? 0 : sunrise!.hashCode) +
    (monthSystem == null ? 0 : monthSystem!.hashCode) +
    (abhijitWednesdayException.hashCode);

  @override
  String toString() => 'PanchangSettings[ayanamsa=$ayanamsa, sunrise=$sunrise, monthSystem=$monthSystem, abhijitWednesdayException=$abhijitWednesdayException]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.ayanamsa != null) {
      json[r'ayanamsa'] = this.ayanamsa;
    } else {
      json[r'ayanamsa'] = null;
    }
    if (this.sunrise != null) {
      json[r'sunrise'] = this.sunrise;
    } else {
      json[r'sunrise'] = null;
    }
    if (this.monthSystem != null) {
      json[r'month_system'] = this.monthSystem;
    } else {
      json[r'month_system'] = null;
    }
      json[r'abhijit_wednesday_exception'] = this.abhijitWednesdayException;
    return json;
  }

  /// Returns a new [PanchangSettings] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PanchangSettings? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PanchangSettings[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PanchangSettings[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PanchangSettings(
        ayanamsa: Ayanamsa.fromJson(json[r'ayanamsa']),
        sunrise: PanchangSettingsSunriseEnum.fromJson(json[r'sunrise']),
        monthSystem: PanchangSettingsMonthSystemEnum.fromJson(json[r'month_system']),
        abhijitWednesdayException: mapValueOfType<bool>(json, r'abhijit_wednesday_exception') ?? true,
      );
    }
    return null;
  }

  static List<PanchangSettings> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PanchangSettings>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PanchangSettings.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PanchangSettings> mapFromJson(dynamic json) {
    final map = <String, PanchangSettings>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PanchangSettings.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PanchangSettings-objects as value to a dart map
  static Map<String, List<PanchangSettings>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PanchangSettings>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PanchangSettings.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}

/// upper_limb: upper edge + refraction (almanac); disc_center: centre + refraction; hindu: centre, no refraction
class PanchangSettingsSunriseEnum {
  /// Instantiate a new enum with the provided [value].
  const PanchangSettingsSunriseEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const upperLimb = PanchangSettingsSunriseEnum._(r'upper_limb');
  static const discCenter = PanchangSettingsSunriseEnum._(r'disc_center');
  static const hindu = PanchangSettingsSunriseEnum._(r'hindu');

  /// List of all possible values in this [enum][PanchangSettingsSunriseEnum].
  static const values = <PanchangSettingsSunriseEnum>[
    upperLimb,
    discCenter,
    hindu,
  ];

  static PanchangSettingsSunriseEnum? fromJson(dynamic value) => PanchangSettingsSunriseEnumTypeTransformer().decode(value);

  static List<PanchangSettingsSunriseEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PanchangSettingsSunriseEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PanchangSettingsSunriseEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [PanchangSettingsSunriseEnum] to String,
/// and [decode] dynamic data back to [PanchangSettingsSunriseEnum].
class PanchangSettingsSunriseEnumTypeTransformer {
  factory PanchangSettingsSunriseEnumTypeTransformer() => _instance ??= const PanchangSettingsSunriseEnumTypeTransformer._();

  const PanchangSettingsSunriseEnumTypeTransformer._();

  String encode(PanchangSettingsSunriseEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a PanchangSettingsSunriseEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  PanchangSettingsSunriseEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'upper_limb': return PanchangSettingsSunriseEnum.upperLimb;
        case r'disc_center': return PanchangSettingsSunriseEnum.discCenter;
        case r'hindu': return PanchangSettingsSunriseEnum.hindu;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PanchangSettingsSunriseEnumTypeTransformer] instance.
  static PanchangSettingsSunriseEnumTypeTransformer? _instance;
}


/// auto: by region (Purnimanta in North Indian states, else Amanta); amanta/purnimanta: user preference, overrides the region
class PanchangSettingsMonthSystemEnum {
  /// Instantiate a new enum with the provided [value].
  const PanchangSettingsMonthSystemEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const auto = PanchangSettingsMonthSystemEnum._(r'auto');
  static const amanta = PanchangSettingsMonthSystemEnum._(r'amanta');
  static const purnimanta = PanchangSettingsMonthSystemEnum._(r'purnimanta');

  /// List of all possible values in this [enum][PanchangSettingsMonthSystemEnum].
  static const values = <PanchangSettingsMonthSystemEnum>[
    auto,
    amanta,
    purnimanta,
  ];

  static PanchangSettingsMonthSystemEnum? fromJson(dynamic value) => PanchangSettingsMonthSystemEnumTypeTransformer().decode(value);

  static List<PanchangSettingsMonthSystemEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PanchangSettingsMonthSystemEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PanchangSettingsMonthSystemEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [PanchangSettingsMonthSystemEnum] to String,
/// and [decode] dynamic data back to [PanchangSettingsMonthSystemEnum].
class PanchangSettingsMonthSystemEnumTypeTransformer {
  factory PanchangSettingsMonthSystemEnumTypeTransformer() => _instance ??= const PanchangSettingsMonthSystemEnumTypeTransformer._();

  const PanchangSettingsMonthSystemEnumTypeTransformer._();

  String encode(PanchangSettingsMonthSystemEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a PanchangSettingsMonthSystemEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  PanchangSettingsMonthSystemEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'auto': return PanchangSettingsMonthSystemEnum.auto;
        case r'amanta': return PanchangSettingsMonthSystemEnum.amanta;
        case r'purnimanta': return PanchangSettingsMonthSystemEnum.purnimanta;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PanchangSettingsMonthSystemEnumTypeTransformer] instance.
  static PanchangSettingsMonthSystemEnumTypeTransformer? _instance;
}


