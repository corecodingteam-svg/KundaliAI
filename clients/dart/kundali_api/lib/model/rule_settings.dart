//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class RuleSettings {
  /// Returns a new [RuleSettings] instance.
  RuleSettings({
    this.kaalSarpPartial = false,
    this.guruChandalIncludeKetu = false,
    this.mahapurushaFromMoon = true,
    this.moonBenefic,
    this.pitraWide = false,
  });

  /// Also report partial Kaal Sarp (one planet outside the axis)
  bool kaalSarpPartial;

  /// Jupiter with Ketu also forms Guru Chandal
  bool guruChandalIncludeKetu;

  /// Also report Pancha Mahapurusha from the Moon (at 0.5 strength, labelled)
  bool mahapurushaFromMoon;

  /// Moon is benefic when waxing (BPHS) or from Shukla to Krishna Ashtami
  RuleSettingsMoonBeneficEnum? moonBenefic;

  /// Wider Pitra dosha definition (Saturn links to Sun/9th)
  bool pitraWide;

  @override
  bool operator ==(Object other) => identical(this, other) || other is RuleSettings &&
    other.kaalSarpPartial == kaalSarpPartial &&
    other.guruChandalIncludeKetu == guruChandalIncludeKetu &&
    other.mahapurushaFromMoon == mahapurushaFromMoon &&
    other.moonBenefic == moonBenefic &&
    other.pitraWide == pitraWide;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kaalSarpPartial.hashCode) +
    (guruChandalIncludeKetu.hashCode) +
    (mahapurushaFromMoon.hashCode) +
    (moonBenefic == null ? 0 : moonBenefic!.hashCode) +
    (pitraWide.hashCode);

  @override
  String toString() => 'RuleSettings[kaalSarpPartial=$kaalSarpPartial, guruChandalIncludeKetu=$guruChandalIncludeKetu, mahapurushaFromMoon=$mahapurushaFromMoon, moonBenefic=$moonBenefic, pitraWide=$pitraWide]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kaal_sarp_partial'] = this.kaalSarpPartial;
      json[r'guru_chandal_include_ketu'] = this.guruChandalIncludeKetu;
      json[r'mahapurusha_from_moon'] = this.mahapurushaFromMoon;
    if (this.moonBenefic != null) {
      json[r'moon_benefic'] = this.moonBenefic;
    } else {
      json[r'moon_benefic'] = null;
    }
      json[r'pitra_wide'] = this.pitraWide;
    return json;
  }

  /// Returns a new [RuleSettings] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static RuleSettings? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "RuleSettings[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "RuleSettings[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return RuleSettings(
        kaalSarpPartial: mapValueOfType<bool>(json, r'kaal_sarp_partial') ?? false,
        guruChandalIncludeKetu: mapValueOfType<bool>(json, r'guru_chandal_include_ketu') ?? false,
        mahapurushaFromMoon: mapValueOfType<bool>(json, r'mahapurusha_from_moon') ?? true,
        moonBenefic: RuleSettingsMoonBeneficEnum.fromJson(json[r'moon_benefic']),
        pitraWide: mapValueOfType<bool>(json, r'pitra_wide') ?? false,
      );
    }
    return null;
  }

  static List<RuleSettings> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <RuleSettings>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = RuleSettings.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, RuleSettings> mapFromJson(dynamic json) {
    final map = <String, RuleSettings>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = RuleSettings.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of RuleSettings-objects as value to a dart map
  static Map<String, List<RuleSettings>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<RuleSettings>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = RuleSettings.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}

/// Moon is benefic when waxing (BPHS) or from Shukla to Krishna Ashtami
class RuleSettingsMoonBeneficEnum {
  /// Instantiate a new enum with the provided [value].
  const RuleSettingsMoonBeneficEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const waxing = RuleSettingsMoonBeneficEnum._(r'waxing');
  static const ashtami = RuleSettingsMoonBeneficEnum._(r'ashtami');

  /// List of all possible values in this [enum][RuleSettingsMoonBeneficEnum].
  static const values = <RuleSettingsMoonBeneficEnum>[
    waxing,
    ashtami,
  ];

  static RuleSettingsMoonBeneficEnum? fromJson(dynamic value) => RuleSettingsMoonBeneficEnumTypeTransformer().decode(value);

  static List<RuleSettingsMoonBeneficEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <RuleSettingsMoonBeneficEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = RuleSettingsMoonBeneficEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [RuleSettingsMoonBeneficEnum] to String,
/// and [decode] dynamic data back to [RuleSettingsMoonBeneficEnum].
class RuleSettingsMoonBeneficEnumTypeTransformer {
  factory RuleSettingsMoonBeneficEnumTypeTransformer() => _instance ??= const RuleSettingsMoonBeneficEnumTypeTransformer._();

  const RuleSettingsMoonBeneficEnumTypeTransformer._();

  String encode(RuleSettingsMoonBeneficEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a RuleSettingsMoonBeneficEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  RuleSettingsMoonBeneficEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'waxing': return RuleSettingsMoonBeneficEnum.waxing;
        case r'ashtami': return RuleSettingsMoonBeneficEnum.ashtami;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [RuleSettingsMoonBeneficEnumTypeTransformer] instance.
  static RuleSettingsMoonBeneficEnumTypeTransformer? _instance;
}


