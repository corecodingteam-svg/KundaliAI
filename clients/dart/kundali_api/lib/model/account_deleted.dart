//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class AccountDeleted {
  /// Returns a new [AccountDeleted] instance.
  AccountDeleted({
    required this.deletedAt,
    required this.backupsPurgedBy,
    required this.firebaseUserDeleted,
  });

  DateTime deletedAt;

  DateTime backupsPurgedBy;

  /// false: the app must also delete the Firebase account (user.delete())
  bool firebaseUserDeleted;

  @override
  bool operator ==(Object other) => identical(this, other) || other is AccountDeleted &&
    other.deletedAt == deletedAt &&
    other.backupsPurgedBy == backupsPurgedBy &&
    other.firebaseUserDeleted == firebaseUserDeleted;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (deletedAt.hashCode) +
    (backupsPurgedBy.hashCode) +
    (firebaseUserDeleted.hashCode);

  @override
  String toString() => 'AccountDeleted[deletedAt=$deletedAt, backupsPurgedBy=$backupsPurgedBy, firebaseUserDeleted=$firebaseUserDeleted]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'deleted_at'] = this.deletedAt.toUtc().toIso8601String();
      json[r'backups_purged_by'] = this.backupsPurgedBy.toUtc().toIso8601String();
      json[r'firebase_user_deleted'] = this.firebaseUserDeleted;
    return json;
  }

  /// Returns a new [AccountDeleted] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static AccountDeleted? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "AccountDeleted[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "AccountDeleted[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return AccountDeleted(
        deletedAt: mapDateTime(json, r'deleted_at', r'')!,
        backupsPurgedBy: mapDateTime(json, r'backups_purged_by', r'')!,
        firebaseUserDeleted: mapValueOfType<bool>(json, r'firebase_user_deleted')!,
      );
    }
    return null;
  }

  static List<AccountDeleted> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <AccountDeleted>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = AccountDeleted.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, AccountDeleted> mapFromJson(dynamic json) {
    final map = <String, AccountDeleted>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = AccountDeleted.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of AccountDeleted-objects as value to a dart map
  static Map<String, List<AccountDeleted>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<AccountDeleted>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = AccountDeleted.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'deleted_at',
    'backups_purged_by',
    'firebase_user_deleted',
  };
}

