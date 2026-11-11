//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ApiSchemasResponsesVersions {
  /// Returns a new [ApiSchemasResponsesVersions] instance.
  ApiSchemasResponsesVersions({
    required this.engineVersion,
    required this.rulesetVersion,
    required this.templateVersion,
    required this.modelVersion,
  });

  String engineVersion;

  String rulesetVersion;

  String templateVersion;

  String modelVersion;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ApiSchemasResponsesVersions &&
    other.engineVersion == engineVersion &&
    other.rulesetVersion == rulesetVersion &&
    other.templateVersion == templateVersion &&
    other.modelVersion == modelVersion;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (engineVersion.hashCode) +
    (rulesetVersion.hashCode) +
    (templateVersion.hashCode) +
    (modelVersion.hashCode);

  @override
  String toString() => 'ApiSchemasResponsesVersions[engineVersion=$engineVersion, rulesetVersion=$rulesetVersion, templateVersion=$templateVersion, modelVersion=$modelVersion]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'engine_version'] = this.engineVersion;
      json[r'ruleset_version'] = this.rulesetVersion;
      json[r'template_version'] = this.templateVersion;
      json[r'model_version'] = this.modelVersion;
    return json;
  }

  /// Returns a new [ApiSchemasResponsesVersions] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ApiSchemasResponsesVersions? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ApiSchemasResponsesVersions[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ApiSchemasResponsesVersions[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ApiSchemasResponsesVersions(
        engineVersion: mapValueOfType<String>(json, r'engine_version')!,
        rulesetVersion: mapValueOfType<String>(json, r'ruleset_version')!,
        templateVersion: mapValueOfType<String>(json, r'template_version')!,
        modelVersion: mapValueOfType<String>(json, r'model_version')!,
      );
    }
    return null;
  }

  static List<ApiSchemasResponsesVersions> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ApiSchemasResponsesVersions>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ApiSchemasResponsesVersions.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ApiSchemasResponsesVersions> mapFromJson(dynamic json) {
    final map = <String, ApiSchemasResponsesVersions>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ApiSchemasResponsesVersions.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ApiSchemasResponsesVersions-objects as value to a dart map
  static Map<String, List<ApiSchemasResponsesVersions>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ApiSchemasResponsesVersions>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ApiSchemasResponsesVersions.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'engine_version',
    'ruleset_version',
    'template_version',
    'model_version',
  };
}

