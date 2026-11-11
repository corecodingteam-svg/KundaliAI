//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class VarshphalOut {
  /// Returns a new [VarshphalOut] instance.
  VarshphalOut({
    required this.solarReturn,
    required this.nextReturn,
    required this.completedYears,
    required this.annualLagna,
    required this.munthaSign,
    required this.munthaHouse,
  });

  DateTime solarReturn;

  DateTime nextReturn;

  int completedYears;

  /// Minimum value: 1
  /// Maximum value: 12
  int annualLagna;

  /// Minimum value: 1
  /// Maximum value: 12
  int munthaSign;

  /// Minimum value: 1
  /// Maximum value: 12
  int munthaHouse;

  @override
  bool operator ==(Object other) => identical(this, other) || other is VarshphalOut &&
    other.solarReturn == solarReturn &&
    other.nextReturn == nextReturn &&
    other.completedYears == completedYears &&
    other.annualLagna == annualLagna &&
    other.munthaSign == munthaSign &&
    other.munthaHouse == munthaHouse;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (solarReturn.hashCode) +
    (nextReturn.hashCode) +
    (completedYears.hashCode) +
    (annualLagna.hashCode) +
    (munthaSign.hashCode) +
    (munthaHouse.hashCode);

  @override
  String toString() => 'VarshphalOut[solarReturn=$solarReturn, nextReturn=$nextReturn, completedYears=$completedYears, annualLagna=$annualLagna, munthaSign=$munthaSign, munthaHouse=$munthaHouse]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'solar_return'] = this.solarReturn.toUtc().toIso8601String();
      json[r'next_return'] = this.nextReturn.toUtc().toIso8601String();
      json[r'completed_years'] = this.completedYears;
      json[r'annual_lagna'] = this.annualLagna;
      json[r'muntha_sign'] = this.munthaSign;
      json[r'muntha_house'] = this.munthaHouse;
    return json;
  }

  /// Returns a new [VarshphalOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static VarshphalOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "VarshphalOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "VarshphalOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return VarshphalOut(
        solarReturn: mapDateTime(json, r'solar_return', r'')!,
        nextReturn: mapDateTime(json, r'next_return', r'')!,
        completedYears: mapValueOfType<int>(json, r'completed_years')!,
        annualLagna: mapValueOfType<int>(json, r'annual_lagna')!,
        munthaSign: mapValueOfType<int>(json, r'muntha_sign')!,
        munthaHouse: mapValueOfType<int>(json, r'muntha_house')!,
      );
    }
    return null;
  }

  static List<VarshphalOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VarshphalOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VarshphalOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, VarshphalOut> mapFromJson(dynamic json) {
    final map = <String, VarshphalOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = VarshphalOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of VarshphalOut-objects as value to a dart map
  static Map<String, List<VarshphalOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<VarshphalOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = VarshphalOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'solar_return',
    'next_return',
    'completed_years',
    'annual_lagna',
    'muntha_sign',
    'muntha_house',
  };
}

