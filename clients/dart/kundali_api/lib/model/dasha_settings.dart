//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DashaSettings {
  /// Returns a new [DashaSettings] instance.
  DashaSettings({
    this.yearDays = 365.25,
  });

  /// Days per dasha year (365.25 default)
  ///
  /// Minimum value: 300.0
  /// Maximum value: 400.0
  num yearDays;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DashaSettings &&
    other.yearDays == yearDays;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (yearDays.hashCode);

  @override
  String toString() => 'DashaSettings[yearDays=$yearDays]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'year_days'] = this.yearDays;
    return json;
  }

  /// Returns a new [DashaSettings] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DashaSettings? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DashaSettings[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DashaSettings[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DashaSettings(
        yearDays: num.parse('${json[r'year_days']}'),
      );
    }
    return null;
  }

  static List<DashaSettings> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaSettings>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaSettings.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DashaSettings> mapFromJson(dynamic json) {
    final map = <String, DashaSettings>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DashaSettings.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DashaSettings-objects as value to a dart map
  static Map<String, List<DashaSettings>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DashaSettings>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DashaSettings.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}

