//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DoubleTransitOut {
  /// Returns a new [DoubleTransitOut] instance.
  DoubleTransitOut({
    required this.month,
    required this.ref,
    required this.house,
  });

  String month;

  DoubleTransitOutRefEnum ref;

  int house;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DoubleTransitOut &&
    other.month == month &&
    other.ref == ref &&
    other.house == house;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (month.hashCode) +
    (ref.hashCode) +
    (house.hashCode);

  @override
  String toString() => 'DoubleTransitOut[month=$month, ref=$ref, house=$house]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'month'] = this.month;
      json[r'ref'] = this.ref;
      json[r'house'] = this.house;
    return json;
  }

  /// Returns a new [DoubleTransitOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DoubleTransitOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DoubleTransitOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DoubleTransitOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DoubleTransitOut(
        month: mapValueOfType<String>(json, r'month')!,
        ref: DoubleTransitOutRefEnum.fromJson(json[r'ref'])!,
        house: mapValueOfType<int>(json, r'house')!,
      );
    }
    return null;
  }

  static List<DoubleTransitOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DoubleTransitOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DoubleTransitOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DoubleTransitOut> mapFromJson(dynamic json) {
    final map = <String, DoubleTransitOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DoubleTransitOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DoubleTransitOut-objects as value to a dart map
  static Map<String, List<DoubleTransitOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DoubleTransitOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DoubleTransitOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'month',
    'ref',
    'house',
  };
}


class DoubleTransitOutRefEnum {
  /// Instantiate a new enum with the provided [value].
  const DoubleTransitOutRefEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const lagna = DoubleTransitOutRefEnum._(r'lagna');
  static const moon = DoubleTransitOutRefEnum._(r'moon');

  /// List of all possible values in this [enum][DoubleTransitOutRefEnum].
  static const values = <DoubleTransitOutRefEnum>[
    lagna,
    moon,
  ];

  static DoubleTransitOutRefEnum? fromJson(dynamic value) => DoubleTransitOutRefEnumTypeTransformer().decode(value);

  static List<DoubleTransitOutRefEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DoubleTransitOutRefEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DoubleTransitOutRefEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [DoubleTransitOutRefEnum] to String,
/// and [decode] dynamic data back to [DoubleTransitOutRefEnum].
class DoubleTransitOutRefEnumTypeTransformer {
  factory DoubleTransitOutRefEnumTypeTransformer() => _instance ??= const DoubleTransitOutRefEnumTypeTransformer._();

  const DoubleTransitOutRefEnumTypeTransformer._();

  String encode(DoubleTransitOutRefEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a DoubleTransitOutRefEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  DoubleTransitOutRefEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'lagna': return DoubleTransitOutRefEnum.lagna;
        case r'moon': return DoubleTransitOutRefEnum.moon;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [DoubleTransitOutRefEnumTypeTransformer] instance.
  static DoubleTransitOutRefEnumTypeTransformer? _instance;
}


