//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class WindowWorking {
  /// Returns a new [WindowWorking] instance.
  WindowWorking({
    required this.rank,
    this.contributions = const {},
    this.months = const [],
  });

  int rank;

  /// Mean weighted contribution per factor
  Map<String, num> contributions;

  List<MonthWorking> months;

  @override
  bool operator ==(Object other) => identical(this, other) || other is WindowWorking &&
    other.rank == rank &&
    _deepEquality.equals(other.contributions, contributions) &&
    _deepEquality.equals(other.months, months);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (rank.hashCode) +
    (contributions.hashCode) +
    (months.hashCode);

  @override
  String toString() => 'WindowWorking[rank=$rank, contributions=$contributions, months=$months]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'rank'] = this.rank;
      json[r'contributions'] = this.contributions;
      json[r'months'] = this.months;
    return json;
  }

  /// Returns a new [WindowWorking] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static WindowWorking? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "WindowWorking[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "WindowWorking[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return WindowWorking(
        rank: mapValueOfType<int>(json, r'rank')!,
        contributions: mapCastOfType<String, num>(json, r'contributions')!,
        months: MonthWorking.listFromJson(json[r'months']),
      );
    }
    return null;
  }

  static List<WindowWorking> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <WindowWorking>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = WindowWorking.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, WindowWorking> mapFromJson(dynamic json) {
    final map = <String, WindowWorking>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = WindowWorking.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of WindowWorking-objects as value to a dart map
  static Map<String, List<WindowWorking>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<WindowWorking>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = WindowWorking.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'rank',
    'contributions',
    'months',
  };
}

