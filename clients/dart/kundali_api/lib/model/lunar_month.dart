//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LunarMonth {
  /// Returns a new [LunarMonth] instance.
  LunarMonth({
    required this.system,
    required this.number,
    required this.key,
    required this.adhika,
  });

  LunarMonthSystemEnum system;

  /// 1 = Chaitra ... 12 = Phalguna
  ///
  /// Minimum value: 1
  /// Maximum value: 12
  int number;

  /// i18n key, e.g. masa.kartika
  String key;

  /// Intercalary (leap) month
  bool adhika;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LunarMonth &&
    other.system == system &&
    other.number == number &&
    other.key == key &&
    other.adhika == adhika;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (system.hashCode) +
    (number.hashCode) +
    (key.hashCode) +
    (adhika.hashCode);

  @override
  String toString() => 'LunarMonth[system=$system, number=$number, key=$key, adhika=$adhika]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'system'] = this.system;
      json[r'number'] = this.number;
      json[r'key'] = this.key;
      json[r'adhika'] = this.adhika;
    return json;
  }

  /// Returns a new [LunarMonth] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LunarMonth? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LunarMonth[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LunarMonth[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LunarMonth(
        system: LunarMonthSystemEnum.fromJson(json[r'system'])!,
        number: mapValueOfType<int>(json, r'number')!,
        key: mapValueOfType<String>(json, r'key')!,
        adhika: mapValueOfType<bool>(json, r'adhika')!,
      );
    }
    return null;
  }

  static List<LunarMonth> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LunarMonth>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LunarMonth.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LunarMonth> mapFromJson(dynamic json) {
    final map = <String, LunarMonth>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LunarMonth.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LunarMonth-objects as value to a dart map
  static Map<String, List<LunarMonth>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LunarMonth>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LunarMonth.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'system',
    'number',
    'key',
    'adhika',
  };
}


class LunarMonthSystemEnum {
  /// Instantiate a new enum with the provided [value].
  const LunarMonthSystemEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const amanta = LunarMonthSystemEnum._(r'amanta');
  static const purnimanta = LunarMonthSystemEnum._(r'purnimanta');

  /// List of all possible values in this [enum][LunarMonthSystemEnum].
  static const values = <LunarMonthSystemEnum>[
    amanta,
    purnimanta,
  ];

  static LunarMonthSystemEnum? fromJson(dynamic value) => LunarMonthSystemEnumTypeTransformer().decode(value);

  static List<LunarMonthSystemEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LunarMonthSystemEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LunarMonthSystemEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [LunarMonthSystemEnum] to String,
/// and [decode] dynamic data back to [LunarMonthSystemEnum].
class LunarMonthSystemEnumTypeTransformer {
  factory LunarMonthSystemEnumTypeTransformer() => _instance ??= const LunarMonthSystemEnumTypeTransformer._();

  const LunarMonthSystemEnumTypeTransformer._();

  String encode(LunarMonthSystemEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a LunarMonthSystemEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  LunarMonthSystemEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'amanta': return LunarMonthSystemEnum.amanta;
        case r'purnimanta': return LunarMonthSystemEnum.purnimanta;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [LunarMonthSystemEnumTypeTransformer] instance.
  static LunarMonthSystemEnumTypeTransformer? _instance;
}


