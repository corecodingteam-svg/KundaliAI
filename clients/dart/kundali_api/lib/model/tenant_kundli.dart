//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class TenantKundli {
  /// Returns a new [TenantKundli] instance.
  TenantKundli({
    required this.chart,
    required this.report,
  });

  ChartPreview chart;

  BirthReport report;

  @override
  bool operator ==(Object other) => identical(this, other) || other is TenantKundli &&
    other.chart == chart &&
    other.report == report;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (chart.hashCode) +
    (report.hashCode);

  @override
  String toString() => 'TenantKundli[chart=$chart, report=$report]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'chart'] = this.chart;
      json[r'report'] = this.report;
    return json;
  }

  /// Returns a new [TenantKundli] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static TenantKundli? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "TenantKundli[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "TenantKundli[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return TenantKundli(
        chart: ChartPreview.fromJson(json[r'chart'])!,
        report: BirthReport.fromJson(json[r'report'])!,
      );
    }
    return null;
  }

  static List<TenantKundli> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <TenantKundli>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = TenantKundli.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, TenantKundli> mapFromJson(dynamic json) {
    final map = <String, TenantKundli>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = TenantKundli.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of TenantKundli-objects as value to a dart map
  static Map<String, List<TenantKundli>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<TenantKundli>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = TenantKundli.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'chart',
    'report',
  };
}

