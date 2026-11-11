//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class MonthOut {
  /// Returns a new [MonthOut] instance.
  MonthOut({
    required this.month,
    required this.score,
    required this.window,
  });

  String month;

  /// Minimum value: 0
  /// Maximum value: 100
  int score;

  /// Rank of the window containing this month
  int? window;

  @override
  bool operator ==(Object other) => identical(this, other) || other is MonthOut &&
    other.month == month &&
    other.score == score &&
    other.window == window;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (month.hashCode) +
    (score.hashCode) +
    (window == null ? 0 : window!.hashCode);

  @override
  String toString() => 'MonthOut[month=$month, score=$score, window=$window]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'month'] = this.month;
      json[r'score'] = this.score;
    if (this.window != null) {
      json[r'window'] = this.window;
    } else {
      json[r'window'] = null;
    }
    return json;
  }

  /// Returns a new [MonthOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static MonthOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "MonthOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "MonthOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return MonthOut(
        month: mapValueOfType<String>(json, r'month')!,
        score: mapValueOfType<int>(json, r'score')!,
        window: mapValueOfType<int>(json, r'window'),
      );
    }
    return null;
  }

  static List<MonthOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MonthOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MonthOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, MonthOut> mapFromJson(dynamic json) {
    final map = <String, MonthOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = MonthOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of MonthOut-objects as value to a dart map
  static Map<String, List<MonthOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<MonthOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = MonthOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'month',
    'score',
    'window',
  };
}

